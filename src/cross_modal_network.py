"""
Attention Aligned Multimodal Fusion for Decentralized Systems: Integrating Text, Image, Sensor, and Tabular Signals
Core Architecture: Heterogeneous Projections, Multi-Head Cross-Modal Attention Alignment, and Modality-Aware Softmax Late Fusion
"""

import math

try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


if TORCH_AVAILABLE:

    class ModalityProjection(nn.Module):
        """
        Projects heterogeneous modality feature vectors (BERT 768d, ViT 512d, LSTM 128d, Tabular 64d)
        into a shared latent representation space of uniform dimension d_common (default: 256).
        """
        def __init__(self, in_dim: int, common_dim: int = 256, dropout: float = 0.1):
            super().__init__()
            self.net = nn.Sequential(
                nn.Linear(in_dim, common_dim),
                nn.LayerNorm(common_dim),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(common_dim, common_dim),
                nn.LayerNorm(common_dim)
            )

        def forward(self, x: torch.Tensor) -> torch.Tensor:
            return self.net(x)


    class MultiHeadCrossModalAttention(nn.Module):
        """
        Core Research Contribution:
        Computes pairwise cross-modal attention affinities across all input modalities:
            Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V
        Returns aligned modality features along with the cross-modal attention affinity matrix.
        """
        def __init__(self, embed_dim: int = 256, num_heads: int = 8, dropout: float = 0.1):
            super().__init__()
            self.embed_dim = embed_dim
            self.num_heads = num_heads
            self.head_dim = embed_dim // num_heads
            assert self.head_dim * num_heads == embed_dim, "embed_dim must be divisible by num_heads"

            self.q_proj = nn.Linear(embed_dim, embed_dim)
            self.k_proj = nn.Linear(embed_dim, embed_dim)
            self.v_proj = nn.Linear(embed_dim, embed_dim)
            self.out_proj = nn.Linear(embed_dim, embed_dim)

            self.layer_norm1 = nn.LayerNorm(embed_dim)
            self.layer_norm2 = nn.LayerNorm(embed_dim)
            self.dropout = nn.Dropout(dropout)

            self.feed_forward = nn.Sequential(
                nn.Linear(embed_dim, embed_dim * 2),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(embed_dim * 2, embed_dim)
            )

        def forward(self, modality_stack: torch.Tensor):
            """
            Input:
                modality_stack: [batch_size, num_modalities, embed_dim]
            Outputs:
                aligned_modalities: [batch_size, num_modalities, embed_dim]
                attention_weights:  [batch_size, num_modalities, num_modalities]
            """
            B, M, D = modality_stack.shape

            # Pre-LN
            normed = self.layer_norm1(modality_stack)

            # Linear projections
            Q = self.q_proj(normed).view(B, M, self.num_heads, self.head_dim).transpose(1, 2)
            K = self.k_proj(normed).view(B, M, self.num_heads, self.head_dim).transpose(1, 2)
            V = self.v_proj(normed).view(B, M, self.num_heads, self.head_dim).transpose(1, 2)

            # Scaled Dot-Product Attention
            scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.head_dim)
            attn_weights = F.softmax(scores, dim=-1)
            attn_weights_dropped = self.dropout(attn_weights)

            # Attention context
            context = torch.matmul(attn_weights_dropped, V)
            context = context.transpose(1, 2).contiguous().view(B, M, D)
            context = self.out_proj(context)

            # Residual 1
            x = modality_stack + self.dropout(context)

            # FFN & Residual 2
            x = x + self.dropout(self.feed_forward(self.layer_norm2(x)))

            # Average attention weights across heads for interpretability [B, M, M]
            mean_attn = attn_weights.mean(dim=1)

            return x, mean_attn


    class ModalityGatedLateFusion(nn.Module):
        """
        Modality-Aware Gated Fusion:
        Learns dynamic gating weights alpha_m for each modality such that sum(alpha_m) = 1.
        Fuses features: F_fusion = sum(alpha_m * F_m)
        """
        def __init__(self, embed_dim: int = 256, num_modalities: int = 4):
            super().__init__()
            self.num_modalities = num_modalities
            self.gate_net = nn.Sequential(
                nn.Linear(embed_dim * num_modalities, 128),
                nn.ReLU(),
                nn.Linear(128, num_modalities)
            )

        def forward(self, aligned_modalities: torch.Tensor):
            """
            Input:
                aligned_modalities: [B, M, D]
            Outputs:
                fused_vector:       [B, D]
                modality_weights:   [B, M]
            """
            B, M, D = aligned_modalities.shape
            flattened = aligned_modalities.view(B, M * D)

            # Learnable gating scores normalized via Softmax
            gate_logits = self.gate_net(flattened)
            modality_weights = F.softmax(gate_logits, dim=-1)  # [B, M]

            # Weighted sum over modalities: sum_m (alpha_m * F_m)
            expanded_weights = modality_weights.unsqueeze(-1)  # [B, M, 1]
            fused_vector = torch.sum(aligned_modalities * expanded_weights, dim=1)  # [B, D]

            return fused_vector, modality_weights


    class MultimodalDecisionSystem(nn.Module):
        """
        End-to-End Decision Architecture:
        1. Modality-Specific Projections -> [B, 256]
        2. Cross-Modal Attention Alignment -> [B, M, 256]
        3. Modality-Aware Gated Late Fusion -> [B, 256]
        4. MLP Decision Head -> Class Logits [B, num_classes]
        """
        def __init__(
            self,
            d_text: int = 768,
            d_image: int = 512,
            d_sensor: int = 128,
            d_tabular: int = 64,
            common_dim: int = 256,
            num_heads: int = 8,
            num_classes: int = 3,  # Low, Medium, High Risk
            dropout: float = 0.1
        ):
            super().__init__()
            self.modality_names = ['text', 'image', 'sensor', 'tabular']

            # 1. Projections
            self.proj_text = ModalityProjection(d_text, common_dim, dropout)
            self.proj_image = ModalityProjection(d_image, common_dim, dropout)
            self.proj_sensor = ModalityProjection(d_sensor, common_dim, dropout)
            self.proj_tabular = ModalityProjection(d_tabular, common_dim, dropout)

            # 2. Cross-Modal Attention Alignment
            self.attention_alignment = MultiHeadCrossModalAttention(
                embed_dim=common_dim,
                num_heads=num_heads,
                dropout=dropout
            )

            # 3. Gated Late Fusion
            self.gated_fusion = ModalityGatedLateFusion(
                embed_dim=common_dim,
                num_modalities=len(self.modality_names)
            )

            # 4. Decision MLP Head
            self.classifier = nn.Sequential(
                nn.Linear(common_dim, common_dim // 2),
                nn.LayerNorm(common_dim // 2),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.Linear(common_dim // 2, num_classes)
            )

        def forward(self, text_feat, image_feat, sensor_feat, tabular_feat):
            """
            Returns:
                logits:             [B, num_classes]
                modality_weights:   [B, num_modalities] (Modality attribution)
                attention_matrix:   [B, num_modalities, num_modalities] (Cross-modal affinities)
            """
            # Step 1: Project to common dimension
            p_text = self.proj_text(text_feat)       # [B, 256]
            p_image = self.proj_image(image_feat)    # [B, 256]
            p_sensor = self.proj_sensor(sensor_feat) # [B, 256]
            p_tab = self.proj_tabular(tabular_feat)  # [B, 256]

            # Stack modalities: [B, 4, 256]
            # Order: 0: text, 1: image, 2: sensor, 3: tabular
            modality_stack = torch.stack([p_text, p_image, p_sensor, p_tab], dim=1)

            # Step 2: Cross-Modal Attention Alignment
            aligned_stack, attention_matrix = self.attention_alignment(modality_stack)

            # Step 3: Modality-Aware Gated Late Fusion
            fused_vector, modality_weights = self.gated_fusion(aligned_stack)

            # Step 4: Decision Classification
            logits = self.classifier(fused_vector)

            return logits, modality_weights, attention_matrix

        def explain(self, text_feat, image_feat, sensor_feat, tabular_feat):
            """
            Explainability helper to return human-interpretable percentage contributions
            and attention relationships for a given sample.
            """
            self.eval()
            with torch.no_grad():
                logits, modality_weights, attn_mat = self.forward(
                    text_feat, image_feat, sensor_feat, tabular_feat
                )
                probs = F.softmax(logits, dim=-1)
                pred_class = torch.argmax(probs, dim=-1)

            weights = modality_weights[0].cpu().numpy()
            explanation = {
                "predicted_class_index": int(pred_class[0]),
                "confidence_score": float(probs[0][pred_class[0]]) * 100.0,
                "modality_contributions": {
                    name: round(float(w) * 100.0, 2)
                    for name, w in zip(self.modality_names, weights)
                },
                "cross_modal_attention_matrix": attn_mat[0].cpu().numpy().tolist()
            }
            return explanation


else:
    # Fallback explanation class when PyTorch is not yet installed
    class MultimodalDecisionSystem:
        def __init__(self, *args, **kwargs):
            pass
        def __call__(self, *args, **kwargs):
            raise NotImplementedError("PyTorch is required to run the neural model. Install via: pip install torch")
