# Configs

YAML configurations for experiments. A config fully specifies a run:
data manifest, seed, encoder, split, models and evaluation. Its
`noetica.reproducibility.config_hash` is stored in each `RunRecord`.

- `experiments/` holds one file per experiment ID.
- Do not edit a config after its experiment has been run. Create a new
  version instead.
