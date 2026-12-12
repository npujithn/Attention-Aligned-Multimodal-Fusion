"""
Byzantine-Robust Aggregation Defense Algorithms
Implements:
1. Standard FedAvg (Baseline, vulnerable)
2. Coordinate-wise Trimmed Mean
3. Coordinate-wise Median
4. Multi-Krum (State-of-the-art geometric outlier filtering)
"""

import torch
from typing import Dict, List, Any, Tuple

class ByzantineRobustAggregator:
    """
    Robust aggregation filtering engine against adversarial gradient attacks:
    Detects and filters out poisoned model updates before global model integration.
    """
    def __init__(self):
        self.supported_algorithms = ["fedavg", "trimmed_mean", "median", "multi_krum"]

    def aggregate(
        self,
        client_updates: List[Dict[str, Any]],
        algorithm: str = "multi_krum",
        byzantine_tolerance_f: int = 1,
        trim_ratio: float = 0.2
    ) -> Tuple[Dict[str, torch.Tensor], Dict[str, Any]]:
        """
        Executes aggregation with chosen robustness algorithm.
        Returns:
          - aggregated_delta: Final clean parameter update
          - robust_metrics: Audit metadata showing rejected vs accepted clients
        """
        algo = algorithm.lower()
        if not client_updates:
            return {}, {"algorithm": algo, "status": "no_updates"}

        # Extract delta updates
        updates = []
        for c in client_updates:
            # Handle both raw deltaUpdate and maskedDelta
            d = c.get("deltaUpdate") or c.get("maskedDelta")
            updates.append(d)

        node_ids = [c["nodeId"] for c in client_updates]
        rejected_nodes = []
        accepted_nodes = list(node_ids)

        if algo == "fedavg":
            # Vulnerable baseline: simple average
            aggregated_delta = self._fedavg(updates)
            
        elif algo == "trimmed_mean":
            # Discards extreme high & low values coordinate-wise
            aggregated_delta = self._trimmed_mean(updates, trim_ratio=trim_ratio)

        elif algo == "median":
            # Coordinate-wise median
            aggregated_delta = self._coordinate_median(updates)

        elif algo == "multi_krum":
            # Multi-Krum geometric neighborhood defense
            aggregated_delta, accepted_indices, rejected_indices = self._multi_krum(
                updates, f=byzantine_tolerance_f
            )
            accepted_nodes = [node_ids[i] for i in accepted_indices]
            rejected_nodes = [node_ids[i] for i in rejected_indices]

        else:
            aggregated_delta = self._fedavg(updates)

        robust_metrics = {
            "algorithm": algo.upper(),
            "totalClients": len(client_updates),
            "acceptedClients": len(accepted_nodes),
            "rejectedClients": len(rejected_nodes),
            "acceptedNodeIds": accepted_nodes,
            "rejectedNodeIds": rejected_nodes,
            "byzantineFilteredRatio": round(len(rejected_nodes) / max(len(client_updates), 1), 2),
            "defenseStatus": "Active" if len(rejected_nodes) > 0 else "Clean"
        }

        return aggregated_delta, robust_metrics

    def _fedavg(self, updates: List[Dict[str, torch.Tensor]]) -> Dict[str, torch.Tensor]:
        """Standard FedAvg."""
        avg = {}
        for k in updates[0]:
            stacked = torch.stack([u[k] for u in updates])
            avg[k] = torch.mean(stacked, dim=0)
        return avg

    def _trimmed_mean(self, updates: List[Dict[str, torch.Tensor]], trim_ratio: float = 0.2) -> Dict[str, torch.Tensor]:
        """Coordinate-wise Trimmed Mean."""
        result = {}
        n = len(updates)
        k_trim = int(n * trim_ratio)
        
        for k in updates[0]:
            stacked = torch.stack([u[k] for u in updates])  # Shape: (n, *param_shape)
            sorted_t, _ = torch.sort(stacked, dim=0)
            if k_trim > 0 and 2 * k_trim < n:
                trimmed = sorted_t[k_trim : n - k_trim]
            else:
                trimmed = sorted_t
            result[k] = torch.mean(trimmed, dim=0)
        return result

    def _coordinate_median(self, updates: List[Dict[str, torch.Tensor]]) -> Dict[str, torch.Tensor]:
        """Coordinate-wise Median."""
        result = {}
        for k in updates[0]:
            stacked = torch.stack([u[k] for u in updates])
            median_val, _ = torch.median(stacked, dim=0)
            result[k] = median_val
        return result

    def _flatten_update(self, update: Dict[str, torch.Tensor]) -> torch.Tensor:
        """Flattens parameter dictionary into a single 1D vector."""
        return torch.cat([v.flatten() for v in update.values()])

    def _multi_krum(
        self,
        updates: List[Dict[str, torch.Tensor]],
        f: int = 1
    ) -> Tuple[Dict[str, torch.Tensor], List[int], List[int]]:
        """
        Multi-Krum algorithm:
        1. Flattens each client update into 1D vector v_i
        2. Computes pairwise Euclidean distance matrix D[i, j] = ||v_i - v_j||^2
        3. For each client i, scores s_i = sum of distances to closest (n - f - 2) neighbors
        4. Selects m = (n - f) clients with lowest Krum scores, discarding outliers
        5. Computes average of the selected clean updates
        """
        n = len(updates)
        flat_vectors = [self._flatten_update(u) for u in updates]
        
        if n <= 2:
            return self._fedavg(updates), list(range(n)), []

        # Bound f so that n - f - 2 >= 1
        safe_f = min(max(f, 1), max(n - 3, 1))
        num_neighbors = max(n - safe_f - 2, 1)

        # Distance matrix
        dist_matrix = torch.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                d = torch.norm(flat_vectors[i] - flat_vectors[j]).item() ** 2
                dist_matrix[i, j] = d
                dist_matrix[j, i] = d

        # Compute Krum scores
        scores = []
        for i in range(n):
            sorted_distances, _ = torch.sort(dist_matrix[i])
            # Exclude distance to self (index 0)
            score = torch.sum(sorted_distances[1 : 1 + num_neighbors]).item()
            scores.append((score, i))

        scores.sort(key=lambda x: x[0])
        
        # Select top m clients (m = n - safe_f)
        m = max(n - safe_f, 1)
        accepted_indices = [idx for _, idx in scores[:m]]
        rejected_indices = [idx for _, idx in scores[m:]]

        # Average accepted updates
        selected_updates = [updates[i] for i in accepted_indices]
        aggregated_delta = self._fedavg(selected_updates)

        return aggregated_delta, accepted_indices, rejected_indices
