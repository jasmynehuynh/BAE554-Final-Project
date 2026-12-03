Configuration files

hermes_config.sanitized.yaml is a copy of the actual local Hermes configuration.
Credential fields and known credential values were redacted before saving.
No .env file, credential store or authentication/session-token file was copied.
Do not copy the redacted values back into a working account configuration.

eval_config.json contains the actual controlled notebook-evaluation settings.
Its temperature, context length and other options are recorded in each request.
These settings apply to the notebook reproduction, not necessarily to a Hermes
Desktop session. The earlier manual Hermes logs did not record temperature.
