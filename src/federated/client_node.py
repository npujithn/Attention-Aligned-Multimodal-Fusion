"""
Decentralized Analytical Pipeline Node with Sovereign Local Ingestion,
Per-Sample DP-SGD, Opacus RDP Accounting, and Federated Evaluation.
Strict boundary: Raw data never leaves this node.
"""

import os
import math
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from typing import Dict, Any, List, Optional, Tuple

try:
    from opacus.accountants import RDPAccountant
    OPACUS_AVAILABLE = True
except ImportError:
    OPACUS_AVAILABLE = False


class AttentionAlignedMultimodalEdgeModel(nn.Module):
    """
    Attention-Aligned Multimodal Edge Architecture for Decentralized Systems.
    Integrates 4 sovereign signal modalities:
      1. Sensor Signals: Microclimate telemetry (temp, humidity, precip) [3-d]
      2. Text Signals: Syndromic search tokens & clinical NLP queries [1-d]
      3. Image Signals: Spatial geo-tile density / ViT patch embeddings [1-d]
      4. Tabular Signals: Structured epidemiological rate-of-change [1-d]

    Architecture:
      - Modality Projections -> Shared common latent space (embed_dim=32)
      - Multi-Head Cross-Modal Scaled Dot-Product Attention:
          Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V
      - Modality-Aware Softmax Gating:
          alpha_m = Softmax(W_g * [F_sensor, F_text, F_image, F_tabular])
          Fused = sum(alpha_m * Aligned_m)
      - Decision Classification Head -> Sigmoid Probability
    """
    def __init__(self, input_dim: int = 6, embed_dim: int = 32, num_heads: int = 4):
        super().__init__()
        self.input_dim = input_dim
        self.embed_dim = embed_dim
        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads
        self.modality_names = ['sensor', 'text', 'image', 'tabular']

        # 1. Modality-Specific Projections into Shared Latent Space
        self.proj_sensor = nn.Sequential(
            nn.Linear(3, embed_dim),
            nn.LayerNorm(embed_dim),
            nn.GELU()
        )
        self.proj_text = nn.Sequential(
            nn.Linear(1, embed_dim),
            nn.LayerNorm(embed_dim),
            nn.GELU()
        )
        self.proj_image = nn.Sequential(
            nn.Linear(1, embed_dim),
            nn.LayerNorm(embed_dim),
            nn.GELU()
        )
        self.proj_tabular = nn.Sequential(
            nn.Linear(1, embed_dim),
            nn.LayerNorm(embed_dim),
            nn.GELU()
        )

        # 2. Multi-Head Cross-Modal Attention Alignment
        self.q_proj = nn.Linear(embed_dim, embed_dim)
        self.k_proj = nn.Linear(embed_dim, embed_dim)
        self.v_proj = nn.Linear(embed_dim, embed_dim)
        self.out_proj = nn.Linear(embed_dim, embed_dim)
        self.attn_norm = nn.LayerNorm(embed_dim)

        # 3. Modality-Aware Gated Late Fusion
        self.gate_net = nn.Sequential(
            nn.Linear(embed_dim * 4, 32),
            nn.ReLU(),
            nn.Linear(32, 4)
        )

        # 4. Decision Classification Head
        self.classifier = nn.Sequential(
            nn.Linear(embed_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid()
        )

    def _project_modalities(self, x: torch.Tensor) -> torch.Tensor:
        """
        Extracts and projects:
          sensor:  x[:, 0:3]
          text:    x[:, 3:4]
          image:   x[:, 4:5]
          tabular: x[:, 5:6]
        Returns: [B, 4, embed_dim]
        """
        B = x.shape[0]
        f_sensor = self.proj_sensor(x[:, 0:3])   # [B, embed_dim]
        f_text = self.proj_text(x[:, 3:4])       # [B, embed_dim]
        f_image = self.proj_image(x[:, 4:5])     # [B, embed_dim]
        f_tab = self.proj_tabular(x[:, 5:6])     # [B, embed_dim]
        return torch.stack([f_sensor, f_text, f_image, f_tab], dim=1) # [B, 4, embed_dim]

    def forward_with_attention(self, x: torch.Tensor):
        B = x.shape[0]
        stack = self._project_modalities(x) # [B, 4, D]

        # Multi-Head Scaled Dot-Product Cross-Attention
        Q = self.q_proj(stack).view(B, 4, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_proj(stack).view(B, 4, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_proj(stack).view(B, 4, self.num_heads, self.head_dim).transpose(1, 2)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.head_dim) # [B, H, 4, 4]
        attn_weights = torch.softmax(scores, dim=-1) # [B, H, 4, 4]

        context = torch.matmul(attn_weights, V) # [B, H, 4, head_dim]
        context = context.transpose(1, 2).contiguous().view(B, 4, self.embed_dim)
        aligned = self.attn_norm(stack + self.out_proj(context)) # [B, 4, D]

        # Average attention across heads for interpretability [B, 4, 4]
        mean_attn = attn_weights.mean(dim=1)

        # Modality-Aware Gated Fusion
        flat_aligned = aligned.view(B, 4 * self.embed_dim)
        gate_logits = self.gate_net(flat_aligned)
        modality_weights = torch.softmax(gate_logits, dim=-1) # [B, 4]

        # Weighted sum: sum_m (alpha_m * Aligned_m)
        fused = torch.sum(aligned * modality_weights.unsqueeze(-1), dim=1) # [B, D]

        preds = self.classifier(fused)
        return preds, mean_attn, modality_weights

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        preds, _, _ = self.forward_with_attention(x)
        return preds


# Backward-compatible alias
LocalMultimodalModel = AttentionAlignedMultimodalEdgeModel


class FederatedNode:
    """
    Autonomous sovereign analytical node.
    Loads and owns local edge dataset from sovereign partition.
    Executes true per-sample DP-SGD, Opacus RDP accounting,
    and local federated evaluation without ever sharing raw tensors.
    """
    def __init__(
        self,
        node_id: str,
        name: str,
        region: str,
        local_data_path: str,
        input_dim: int = 6
    ):
        self.node_id = node_id
        self.name = name
        self.region = region
        self.local_data_path = local_data_path
        
        # Load sovereign local dataset from disk
        if os.path.exists(local_data_path):
            self.df_local = pd.read_csv(local_data_path)
        else:
            self.df_local = pd.DataFrame()
            
        self.sample_count = len(self.df_local)
        
        # Local PyTorch Model
        self.model = LocalMultimodalModel(input_dim=input_dim)
        
        # Formal Opacus / Rényi DP Accounting
        self.target_delta = 1e-5
        self.cumulative_epsilon = 0.0
        self.total_rounds_participated = 0
        self.total_steps_taken = 0
        if OPACUS_AVAILABLE:
            self.rdp_accountant = RDPAccountant()
        else:
            self.rdp_accountant = None
        
        # Prepare local tensors with Time-Lagged Surge Formulation (No target leakage)
        self._prepare_local_tensors()

    def _prepare_local_tensors(self):
        """
        Extracts multimodal features at time t and constructs future surge target at time t+1.
        Eliminates target leakage completely: X_t predicts Y_t+1.
        """
        if self.df_local.empty or len(self.df_local) < 3:
            # Fallback initialization for edge case
            self.train_X = torch.zeros((4, 6), dtype=torch.float32)
            self.train_y = torch.zeros((4, 1), dtype=torch.float32)
            self.test_X = torch.zeros((2, 6), dtype=torch.float32)
            self.test_y = torch.zeros((2, 1), dtype=torch.float32)
            self.X = self.train_X
            self.y = self.train_y
            return

        df = self.df_local.copy().sort_values('date').reset_index(drop=True)

        # Handle missing data with explicit median imputation
        numeric_cols = ['temp', 'humidity', 'precip', 'search_interest', 'spatial_score', 'active_cases']
        for col in numeric_cols:
            if col in df.columns:
                med_val = df[col].median()
                df[col] = df[col].fillna(med_val)
            else:
                df[col] = 0.5

        features = []
        labels = []
        n = len(df)

        for t in range(1, n - 1):
            # Features at time t
            temp_norm = float(df.loc[t, 'temp']) / 45.0
            humidity_norm = float(df.loc[t, 'humidity']) / 100.0
            precip_norm = float(df.loc[t, 'precip']) / 50.0
            search_norm = float(df.loc[t, 'search_interest']) / 100.0
            spatial_norm = float(df.loc[t, 'spatial_score'])
            
            # Historical rate of change at time t (lagged trend, not target)
            prev_cases = max(float(df.loc[t - 1, 'active_cases']), 1.0)
            curr_cases = max(float(df.loc[t, 'active_cases']), 1.0)
            case_growth_lag = (curr_cases - prev_cases) / prev_cases

            x_vec = [
                min(max(temp_norm, 0.0), 1.0),
                min(max(humidity_norm, 0.0), 1.0),
                min(max(precip_norm, 0.0), 1.0),
                min(max(search_norm, 0.0), 1.0),
                min(max(spatial_norm, 0.0), 1.0),
                min(max(case_growth_lag + 0.5, 0.0), 2.0)
            ]
            features.append(x_vec)

            # Target at time t+1: surge flag if next-day cases exceed current by > 3%
            next_cases = float(df.loc[t + 1, 'active_cases'])
            surge_target = 1.0 if next_cases > (curr_cases * 1.03) else 0.0
            labels.append([surge_target])

        X_all = torch.tensor(features, dtype=torch.float32)
        y_all = torch.tensor(labels, dtype=torch.float32)

        # Chronological 75% train / 25% test split
        split_idx = max(int(len(X_all) * 0.75), 1)
        self.train_X = X_all[:split_idx]
        self.train_y = y_all[:split_idx]
        self.test_X = X_all[split_idx:] if split_idx < len(X_all) else X_all[:split_idx]
        self.test_y = y_all[split_idx:] if split_idx < len(y_all) else y_all[:split_idx]
        
        self.X = self.train_X
        self.y = self.train_y

    def get_parameters(self) -> Dict[str, torch.Tensor]:
        """Returns cloned local model state dictionary."""
        return {k: v.clone().detach() for k, v in self.model.state_dict().items()}

    def set_parameters(self, global_params: Dict[str, torch.Tensor]):
        """Updates local model parameters with broadcast global model."""
        self.model.load_state_dict(global_params)

    def train_local_round(
        self,
        epochs: int = 3,
        lr: float = 0.05,
        dp_enabled: bool = True,
        clip_norm: float = 1.0,
        noise_multiplier: float = 1.1,
        is_byzantine: bool = False,
        attack_type: str = "sign_flip"
    ) -> Dict[str, Any]:
        """
        Executes true per-sample DP-SGD training on local private partition:
        1. Compute gradient for each sample individually
        2. Clip individual gradient norm: g_i / max(1, ||g_i||_2 / C)
        3. Sum clipped gradients and add calibrated Gaussian noise N(0, σ² C² I)
        4. Formal Opacus RDP Accounting
        """
        self.model.train()
        criterion = nn.BCELoss()
        optimizer = optim.SGD(self.model.parameters(), lr=lr)

        initial_params = self.get_parameters()
        total_loss = 0.0
        n_samples = len(self.train_X)
        param_list = list(self.model.parameters())

        for epoch in range(epochs):
            epoch_loss = 0.0
            
            if dp_enabled:
                # Per-sample gradient clipping accumulator
                accumulated_clipped_grads = [torch.zeros_like(p) for p in param_list]
                
                for i in range(n_samples):
                    optimizer.zero_grad()
                    x_i = self.train_X[i:i+1]
                    y_i = self.train_y[i:i+1]
                    pred_i = self.model(x_i)
                    loss_i = criterion(pred_i, y_i)
                    loss_i.backward()
                    epoch_loss += loss_i.item()

                    # Compute individual sample gradient norm
                    total_norm = 0.0
                    for p in param_list:
                        if p.grad is not None:
                            total_norm += p.grad.data.norm(2).item() ** 2
                    total_norm = math.sqrt(total_norm)

                    # Clip individual gradient to max_norm C
                    clip_coef = clip_norm / max(total_norm, clip_norm)
                    for p_idx, p in enumerate(param_list):
                        if p.grad is not None:
                            accumulated_clipped_grads[p_idx].add_(p.grad.data * clip_coef)

                # Add calibrated Gaussian noise scaled to sensitivity C = clip_norm
                optimizer.zero_grad()
                for p_idx, p in enumerate(param_list):
                    # sigma = noise_multiplier * clip_norm
                    noise = torch.randn_like(p) * (noise_multiplier * clip_norm)
                    p.grad = (accumulated_clipped_grads[p_idx] + noise) / max(n_samples, 1)

                optimizer.step()
                self.total_steps_taken += 1

                # Formal Opacus / RDP Accounting step
                sample_rate = min(float(n_samples) / 100.0, 1.0)
                if self.rdp_accountant is not None:
                    self.rdp_accountant.step(noise_multiplier=noise_multiplier, sample_rate=sample_rate)
                    self.cumulative_epsilon = self.rdp_accountant.get_epsilon(delta=self.target_delta)
                else:
                    # Analytical RDP Moments Accountant fallback over alpha in [2, 64]
                    alphas = [1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 8.0, 16.0, 32.0, 64.0]
                    rdp_eps = []
                    for alpha in alphas:
                        eps_alpha = (self.total_steps_taken * alpha * (sample_rate ** 2)) / (2.0 * (noise_multiplier ** 2))
                        eps_total = eps_alpha + math.log(1.0 / self.target_delta) / (alpha - 1.0)
                        rdp_eps.append(eps_total)
                    self.cumulative_epsilon = min(rdp_eps)

            else:
                # Standard non-private mini-batch SGD
                optimizer.zero_grad()
                preds = self.model(self.train_X)
                loss = criterion(preds, self.train_y)
                loss.backward()
                epoch_loss += loss.item() * n_samples
                optimizer.step()

            total_loss += (epoch_loss / max(n_samples, 1))

        # Compute parameter update delta: Δw = w_local - w_global
        updated_params = self.get_parameters()
        delta_update = {}
        for k in updated_params:
            delta_update[k] = updated_params[k] - initial_params[k]

        # Simulate Byzantine attacker if configured
        if is_byzantine:
            delta_update = self._apply_byzantine_attack(delta_update, attack_type)

        self.total_rounds_participated += 1

        # Local training set accuracy and multimodal cross-attention extraction
        self.model.eval()
        with torch.no_grad():
            eval_preds, attn_mat, mod_weights = self.model.forward_with_attention(self.train_X)
            classes = (eval_preds >= 0.5).float()
            correct = (classes == self.train_y).sum().item()
            accuracy = round((correct / max(len(self.train_y), 1)) * 100.0, 1)

            mean_attn = attn_mat.mean(dim=0).cpu().numpy().tolist()
            mean_weights = mod_weights.mean(dim=0).cpu().numpy().tolist()

        avg_loss = round(total_loss / max(epochs, 1), 4)

        return {
            "nodeId": self.node_id,
            "name": self.name,
            "region": self.region,
            "samples": self.sample_count,
            "loss": avg_loss,
            "accuracy": accuracy,
            "deltaUpdate": delta_update,
            "epsilon": round(float(self.cumulative_epsilon), 3),
            "isByzantine": is_byzantine,
            "attackType": attack_type if is_byzantine else "none",
            "modalityContributions": {
                "sensor": round(float(mean_weights[0]) * 100.0, 1),
                "text": round(float(mean_weights[1]) * 100.0, 1),
                "image": round(float(mean_weights[2]) * 100.0, 1),
                "tabular": round(float(mean_weights[3]) * 100.0, 1)
            },
            "attentionMatrix": mean_attn
        }

    def evaluate_global_model(self, global_params: Dict[str, torch.Tensor]) -> Dict[str, Any]:
        """
        Federated Evaluation: Evaluates candidate model locally on node's private test partition.
        Returns only scalar summary statistics (TP, FP, TN, FN, loss_sum, n).
        Zero raw sample tensors leave the node.
        """
        eval_model = LocalMultimodalModel(input_dim=6)
        eval_model.load_state_dict(global_params)
        eval_model.eval()

        criterion = nn.BCELoss(reduction='sum')
        with torch.no_grad():
            preds = eval_model(self.test_X)
            loss_sum = criterion(preds, self.test_y).item()
            binary_preds = (preds >= 0.5).float()

            tp = float(((binary_preds == 1.0) & (self.test_y == 1.0)).sum().item())
            fp = float(((binary_preds == 1.0) & (self.test_y == 0.0)).sum().item())
            tn = float(((binary_preds == 0.0) & (self.test_y == 0.0)).sum().item())
            fn = float(((binary_preds == 0.0) & (self.test_y == 1.0)).sum().item())
            n = float(len(self.test_y))

        return {
            "nodeId": self.node_id,
            "tp": tp,
            "fp": fp,
            "tn": tn,
            "fn": fn,
            "loss_sum": loss_sum,
            "n": n
        }

    def get_causal_sufficient_statistics(
        self,
        treatment_col: str = "temp",
        outcome_col: str = "active_cases",
        confounder_cols: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Federated Causal Estimation via Distributed Sufficient Statistics:
        Computes local covariance matrices S_zz = Z^T Z and S_zy = Z^T Y.
        No raw data records are transmitted.
        """
        if confounder_cols is None:
            confounder_cols = ["humidity", "precip", "search_interest", "spatial_score"]

        df = self.df_local.copy()
        if df.empty or len(df) < 3:
            return {"S_zz": [], "S_zy": [], "n": 0}

        col_map = {str(c).lower().strip(): c for c in df.columns}
        real_t_col = col_map.get(treatment_col.lower().strip(), None)
        real_o_col = col_map.get(outcome_col.lower().strip(), None)

        if not real_t_col:
            df[treatment_col] = 25.0
            real_t_col = treatment_col
        if not real_o_col:
            df[outcome_col] = 500.0
            real_o_col = outcome_col

        # Fixed confounder dimension across all nodes to ensure matrix alignment
        n = len(df)
        ones = np.ones((n, 1))
        
        t_vals = df[real_t_col].fillna(df[real_t_col].median()).values.reshape(-1, 1).astype(float)
        # Normalize treatment
        t_std = np.std(t_vals)
        t_norm = (t_vals - np.mean(t_vals)) / (t_std if t_std > 1e-6 else 1.0)

        # Confounders with guaranteed identical dimensions across all decentralized nodes
        w_list = []
        for c in confounder_cols:
            real_c = col_map.get(c.lower().strip(), None)
            if real_c and real_c in df.columns:
                vals = df[real_c].fillna(df[real_c].median()).values.reshape(-1, 1).astype(float)
            else:
                vals = np.full((n, 1), 50.0)
            v_std = np.std(vals)
            v_norm = (vals - np.mean(vals)) / (v_std if v_std > 1e-6 else 1.0)
            w_list.append(v_norm)

        if w_list:
            W = np.hstack(w_list)
            Z = np.hstack([ones, t_norm, W])
        else:
            Z = np.hstack([ones, t_norm])

        # Outcome vector Y
        y_vals = df[real_o_col].fillna(df[real_o_col].median()).values.reshape(-1, 1).astype(float)
        
        # Local sufficient statistics:
        S_zz = (Z.T @ Z)
        S_zy = (Z.T @ y_vals)

        return {
            "nodeId": self.node_id,
            "S_zz": S_zz.tolist(),
            "S_zy": S_zy.tolist(),
            "confounders": avail_confounders,
            "n": int(n)
        }

    def _apply_byzantine_attack(
        self,
        delta: Dict[str, torch.Tensor],
        attack_type: str
    ) -> Dict[str, torch.Tensor]:
        """Simulates malicious parameter poisoning attacks."""
        poisoned = {}
        for k, v in delta.items():
            if attack_type == "sign_flip":
                # Reverse gradient direction to maximize loss
                poisoned[k] = -1.0 * v * 3.0
            elif attack_type == "scaling":
                # Extreme amplification to hijack aggregation
                poisoned[k] = v * 50.0
            elif attack_type == "gaussian_noise":
                # Heavy Gaussian noise injection
                poisoned[k] = torch.randn_like(v) * 2.5
            else:
                poisoned[k] = -1.0 * v
        return poisoned
