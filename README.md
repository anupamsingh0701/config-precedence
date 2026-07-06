# 12-Factor Config Precedence Service

This repository implements a FastAPI service that merges four configuration layers and supports CLI overrides via query parameters, following 12-Factor App configuration best practices.

## Configuration Precedence Layers

The configurations are merged from lowest to highest precedence:

1. **Defaults (Hardcoded)**
   - `port`: 8000
   - `workers`: 1
   - `debug`: `false`
   - `log_level`: `info`
   - `api_key`: `default-secret-000`

2. **Environment-Specific YAML** (`config.<env>.yaml`)
   - Defaults to `config.development.yaml` containing:
     - `port`: 8317
     - `workers`: 12

3. **Dotenv File** (`.env`)
   - Contains:
     - `NUM_WORKERS=3`
     - `APP_DEBUG=false`
     - `APP_LOG_LEVEL=debug`
     - `APP_API_KEY=key-42he2gqkoo`

4. **OS Environment Variables** (Any variable starting with `APP_` prefix)
   - Matches: `APP_API_KEY=key-7pu3j50pa4`

5. **CLI Overrides (Highest Precedence)**
   - Passed via query parameters `?set=key=value`. Multiple set params are allowed, e.g., `?set=port=9000&set=debug=true`.

---

## Endpoint

### `GET /effective-config`

Returns the merged configuration JSON.

#### Response Example
```json
{
  "port": 8317,
  "workers": 3,
  "debug": false,
  "log_level": "debug",
  "api_key": "****"
}
```

#### Rules & Special Cases
- **Type Coercion**:
  - `port`, `workers` -> `integer`
  - `debug` -> `boolean` (case-insensitive `true`/`1`/`yes`/`on` is coerced to `True`, all other values are coerced to `False`)
  - `log_level` and all other keys -> `string`
- **Aliases**: `NUM_WORKERS` resolves to the `workers` key.
- **Secrets Masking**: `api_key` is masked to `****` in the final JSON response.
- **CORS**: Configured to support cross-origin requests from any origin.

---

## Running Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

3. Open in your browser:
   [http://localhost:8000/effective-config](http://localhost:8000/effective-config)

---

## Testing

Run unit tests verifying the merging precedence and type coercion rules:
```bash
python -m unittest test_config.py
```

---

## Deploying on Render

To deploy this service on Render:

1. Create a new **Web Service** on Render.
2. Link this GitHub repository (`https://github.com/anupamsingh0701/config-precedence`).
3. Select **Docker** as the environment (Render will automatically detect the `Dockerfile` and build it).
4. Set any OS-level environment variables you want to test (e.g. `APP_API_KEY=key-7pu3j50pa4` under Environment settings).
5. Deploy the service.
