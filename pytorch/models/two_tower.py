"""Two-Tower 双塔推荐模型与 BPR 损失"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class TwoTower(nn.Module):
    """用户塔 + 题目塔，输出 L2 归一化向量后点积打分"""

    def __init__(
        self,
        n_users: int,
        n_problems: int,
        n_tags: int,
        vec_dim: int = 512,
        emb_dim: int = 64,
        dropout: float = 0.2,
    ):
        super().__init__()
        self.n_users = n_users
        self.n_problems = n_problems
        self.n_tags = n_tags
        self.vec_dim = vec_dim
        self.emb_dim = emb_dim

        # 用户塔
        self.user_emb = nn.Embedding(n_users, emb_dim)
        self.user_mlp = nn.Sequential(
            nn.Linear(emb_dim, 128),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(128, emb_dim),
        )

        # 题目塔：题目 id 向量 + 题干语义向量 + 标签多热 + 难度
        self.prob_emb = nn.Embedding(n_problems, emb_dim)
        in_dim = emb_dim + vec_dim + n_tags + 1
        self.prob_mlp = nn.Sequential(
            nn.Linear(in_dim, 256),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(256, emb_dim),
        )

        self._init_weights()

    def _init_weights(self) -> None:
        nn.init.normal_(self.user_emb.weight, 0.0, 0.05)
        nn.init.normal_(self.prob_emb.weight, 0.0, 0.05)
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                nn.init.zeros_(module.bias)

    def user_tower(self, uids: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.user_mlp(self.user_emb(uids)), dim=-1)

    def problem_tower(
        self,
        pids: torch.Tensor,
        pvecs: torch.Tensor,
        ptags: torch.Tensor,
        pdiff: torch.Tensor,
    ) -> torch.Tensor:
        x = torch.cat([self.prob_emb(pids), pvecs, ptags, pdiff.unsqueeze(-1)], dim=-1)
        return F.normalize(self.prob_mlp(x), dim=-1)

    def forward(
        self,
        uids: torch.Tensor,
        pids: torch.Tensor,
        pvecs: torch.Tensor,
        ptags: torch.Tensor,
        pdiff: torch.Tensor,
    ) -> torch.Tensor:
        u = self.user_tower(uids)
        p = self.problem_tower(pids, pvecs, ptags, pdiff)
        return (u * p).sum(dim=-1)


def bpr_loss(pos_score: torch.Tensor, neg_score: torch.Tensor) -> torch.Tensor:
    """BPR 成对排序损失：让正样本分数高于负样本分数"""
    return -F.logsigmoid(pos_score - neg_score).mean()
