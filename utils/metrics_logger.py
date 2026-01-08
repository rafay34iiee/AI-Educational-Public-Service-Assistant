import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import statistics

class MetricsLogger:
    """
    Logs and tracks evaluation metrics for the assistance system.
    Metrics include: response time, intent classification, factual consistency.
    """
    
    def __init__(self, log_file: str = "data/metrics_log.jsonl"):
        """
        Initialize metrics logger.
        
        Args:
            log_file: Path to store metrics logs
        """
        self.log_file = log_file
        self.metrics_buffer = []
        
        # Create log directory if it doesn't exist
        Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)

    def log_query_processing(self, 
                           query: str,
                           intent: str,
                           response_time: float,
                           mode: str,
                           verification_score: Optional[float] = None,
                           confidence_score: Optional[float] = None,
                           success: bool = True,
                           error_message: Optional[str] = None):
        """
        Log a complete query processing event.
        
        Args:
            query: User query
            intent: Detected intent
            response_time: Time taken to process (seconds)
            mode: Assistance mode used
            verification_score: Confidence/verification score (0-1)
            confidence_score: Overall confidence score (0-1)
            success: Whether processing succeeded
            error_message: Error message if processing failed
        """
        metric = {
            "timestamp": datetime.now().isoformat(),
            "query": query[:100],  # Truncate for privacy
            "intent": intent,
            "response_time_seconds": round(response_time, 3),
            "mode": mode,
            "verification_score": round(verification_score, 3) if verification_score else None,
            "confidence_score": round(confidence_score, 3) if confidence_score else None,
            "success": success,
            "error_message": error_message
        }
        
        self._write_metric(metric)
        self.metrics_buffer.append(metric)

    def log_intent_classification(self,
                                 query: str,
                                 predicted_intent: str,
                                 ground_truth: Optional[str] = None):
        """
        Log intent classification result.
        
        Args:
            query: User query
            predicted_intent: Predicted intent category
            ground_truth: Actual intent (if available for comparison)
        """
        is_correct = predicted_intent == ground_truth if ground_truth else None
        
        metric = {
            "timestamp": datetime.now().isoformat(),
            "event_type": "intent_classification",
            "query": query[:100],
            "predicted_intent": predicted_intent,
            "ground_truth": ground_truth,
            "is_correct": is_correct
        }
        
        self._write_metric(metric)
        self.metrics_buffer.append(metric)

    def log_verification_result(self,
                               query: str,
                               confidence_score: float,
                               is_supported: bool,
                               keyword_overlap: float,
                               presence_score: float):
        """
        Log verification/factual consistency results.
        
        Args:
            query: Original query
            confidence_score: Overall confidence
            is_supported: Whether answer is supported by sources
            keyword_overlap: Keyword overlap score
            presence_score: Content presence score
        """
        metric = {
            "timestamp": datetime.now().isoformat(),
            "event_type": "verification",
            "query": query[:100],
            "confidence_score": round(confidence_score, 3),
            "is_supported": is_supported,
            "keyword_overlap": round(keyword_overlap, 3),
            "presence_score": round(presence_score, 3)
        }
        
        self._write_metric(metric)
        self.metrics_buffer.append(metric)

    def _write_metric(self, metric: Dict):
        """Write metric to log file."""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(metric) + '\n')
        except Exception as e:
            print(f"Error writing metric: {e}")

    def get_summary_statistics(self, num_records: Optional[int] = None) -> Dict:
        """
        Get summary statistics from logged metrics.
        
        Args:
            num_records: Number of recent records to analyze (None = all)
        
        Returns:
            Dictionary with summary statistics
        """
        metrics = self._load_metrics(num_records)
        
        if not metrics:
            return {
                "total_queries": 0,
                "message": "No metrics recorded yet"
            }
        
        # Filter for query processing events
        query_metrics = [m for m in metrics if "response_time_seconds" in m]
        verification_metrics = [m for m in metrics if m.get("event_type") == "verification"]
        intent_metrics = [m for m in metrics if m.get("event_type") == "intent_classification"]
        
        summary = {
            "total_queries": len(query_metrics),
            "total_events": len(metrics),
            "response_time": {},
            "verification_stats": {},
            "intent_classification": {},
            "mode_distribution": {},
            "success_rate": 0.0
        }
        
        # Response time statistics
        if query_metrics:
            response_times = [m["response_time_seconds"] for m in query_metrics if "response_time_seconds" in m]
            if response_times:
                summary["response_time"] = {
                    "average_seconds": round(statistics.mean(response_times), 3),
                    "median_seconds": round(statistics.median(response_times), 3),
                    "min_seconds": round(min(response_times), 3),
                    "max_seconds": round(max(response_times), 3),
                    "stdev_seconds": round(statistics.stdev(response_times), 3) if len(response_times) > 1 else 0
                }
            
            # Success rate
            successful = sum(1 for m in query_metrics if m.get("success", True))
            summary["success_rate"] = round(successful / len(query_metrics), 3)
            
            # Mode distribution
            for metric in query_metrics:
                mode = metric.get("mode", "unknown")
                summary["mode_distribution"][mode] = summary["mode_distribution"].get(mode, 0) + 1
        
        # Verification statistics
        if verification_metrics:
            confidence_scores = [m["confidence_score"] for m in verification_metrics if "confidence_score" in m]
            support_count = sum(1 for m in verification_metrics if m.get("is_supported"))
            
            if confidence_scores:
                summary["verification_stats"] = {
                    "average_confidence": round(statistics.mean(confidence_scores), 3),
                    "median_confidence": round(statistics.median(confidence_scores), 3),
                    "supported_percentage": round(support_count / len(verification_metrics) * 100, 1),
                    "average_keyword_overlap": round(
                        statistics.mean([m["keyword_overlap"] for m in verification_metrics]),
                        3
                    ),
                    "average_presence_score": round(
                        statistics.mean([m["presence_score"] for m in verification_metrics]),
                        3
                    )
                }
        
        # Intent classification accuracy
        if intent_metrics:
            correct_predictions = sum(1 for m in intent_metrics if m.get("is_correct"))
            labeled_metrics = [m for m in intent_metrics if m.get("is_correct") is not None]
            
            summary["intent_classification"] = {
                "total_predictions": len(intent_metrics),
                "labeled_ground_truth": len(labeled_metrics),
                "accuracy": round(correct_predictions / len(labeled_metrics), 3) if labeled_metrics else None,
            }
        
        return summary

    def get_intent_distribution(self, num_records: Optional[int] = None) -> Dict[str, int]:
        """
        Get distribution of detected intents.
        
        Args:
            num_records: Number of recent records to analyze
        
        Returns:
            Dictionary with intent counts
        """
        metrics = self._load_metrics(num_records)
        intent_dist = {}
        
        for metric in metrics:
            if "intent" in metric:
                intent = metric["intent"]
                intent_dist[intent] = intent_dist.get(intent, 0) + 1
        
        return intent_dist

    def get_performance_by_mode(self, num_records: Optional[int] = None) -> Dict:
        """
        Get performance metrics grouped by assistance mode.
        
        Args:
            num_records: Number of recent records to analyze
        
        Returns:
            Dictionary with per-mode statistics
        """
        metrics = self._load_metrics(num_records)
        query_metrics = [m for m in metrics if "response_time_seconds" in m]
        
        mode_stats = {}
        
        for metric in query_metrics:
            mode = metric.get("mode", "unknown")
            if mode not in mode_stats:
                mode_stats[mode] = {
                    "count": 0,
                    "response_times": [],
                    "confidence_scores": [],
                    "success_count": 0
                }
            
            mode_stats[mode]["count"] += 1
            mode_stats[mode]["response_times"].append(metric["response_time_seconds"])
            if metric.get("confidence_score"):
                mode_stats[mode]["confidence_scores"].append(metric["confidence_score"])
            if metric.get("success", True):
                mode_stats[mode]["success_count"] += 1
        
        # Calculate aggregates
        result = {}
        for mode, stats in mode_stats.items():
            result[mode] = {
                "count": stats["count"],
                "avg_response_time": round(statistics.mean(stats["response_times"]), 3),
                "avg_confidence": round(statistics.mean(stats["confidence_scores"]), 3) if stats["confidence_scores"] else None,
                "success_rate": round(stats["success_count"] / stats["count"], 3)
            }
        
        return result

    def _load_metrics(self, num_records: Optional[int] = None) -> List[Dict]:
        """Load metrics from log file."""
        metrics = []
        
        try:
            if Path(self.log_file).exists():
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    # Load most recent records
                    lines = lines[-num_records:] if num_records else lines
                    for line in lines:
                        try:
                            metrics.append(json.loads(line))
                        except json.JSONDecodeError:
                            continue
        except Exception as e:
            print(f"Error loading metrics: {e}")
        
        return metrics

    def clear_metrics(self):
        """Clear all logged metrics."""
        try:
            Path(self.log_file).unlink(missing_ok=True)
            self.metrics_buffer = []
            print(f"Metrics cleared from {self.log_file}")
        except Exception as e:
            print(f"Error clearing metrics: {e}")

    def export_metrics(self, export_file: str = "data/metrics_export.json"):
        """
        Export current metrics to a JSON file.
        
        Args:
            export_file: Path to export metrics
        """
        try:
            metrics = self._load_metrics()
            Path(export_file).parent.mkdir(parents=True, exist_ok=True)
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(metrics, f, indent=2)
            print(f"Metrics exported to {export_file}")
        except Exception as e:
            print(f"Error exporting metrics: {e}")
