"""Models predicting neural responses from sensory representations.

Phase 1 provides only an interface and a probabilistic linear baseline.
Deep (PyTorch) and graph (PyG) models are Phase 3 work and must import their
frameworks lazily.
"""

from noetica.neural_models.base import BayesianLinearResponseModel, ResponseModel

__all__ = ["BayesianLinearResponseModel", "ResponseModel"]
