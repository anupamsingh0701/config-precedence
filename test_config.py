import os
import unittest
from fastapi.testclient import TestClient
from main import app, normalize_key, coerce_value

class TestConfigMerge(unittest.TestCase):
    def setUp(self):
        # Store original environment variables
        self.original_environ = dict(os.environ)
        # Clear APP_* env variables to start with a clean slate
        for k in list(os.environ.keys()):
            if k.upper().startswith("APP_"):
                del os.environ[k]
        # Set our assigned OS environment variable
        os.environ["APP_API_KEY"] = "key-7pu3j50pa4"

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.original_environ)

    def test_keys_normalization(self):
        self.assertEqual(normalize_key("NUM_WORKERS"), "workers")
        self.assertEqual(normalize_key("APP_DEBUG"), "debug")
        self.assertEqual(normalize_key("APP_API_KEY"), "api_key")
        self.assertEqual(normalize_key("APP_NUM_WORKERS"), "workers")
        self.assertEqual(normalize_key("port"), "port")

    def test_type_coercion(self):
        self.assertEqual(coerce_value("port", "8317"), 8317)
        self.assertEqual(coerce_value("workers", "12"), 12)
        self.assertEqual(coerce_value("debug", "true"), True)
        self.assertEqual(coerce_value("debug", "1"), True)
        self.assertEqual(coerce_value("debug", "yes"), True)
        self.assertEqual(coerce_value("debug", "on"), True)
        self.assertEqual(coerce_value("debug", "False"), False)
        self.assertEqual(coerce_value("debug", "no"), False)
        self.assertEqual(coerce_value("log_level", "debug"), "debug")

    def test_effective_config_endpoint(self):
        client = TestClient(app)
        
        # Test base merging logic without overrides
        response = client.get("/effective-config")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        
        # Verify correctness of merge
        # defaults (8000) -> config.development.yaml (8317)
        self.assertEqual(data["port"], 8317) 
        # config.development.yaml (12) -> .env NUM_WORKERS (3)
        self.assertEqual(data["workers"], 3) 
        # .env APP_DEBUG (false)
        self.assertEqual(data["debug"], False) 
        # .env APP_LOG_LEVEL (debug)
        self.assertEqual(data["log_level"], "debug") 
        # masked api_key
        self.assertEqual(data["api_key"], "****") 
        
        # Test with overrides
        response_overrides = client.get("/effective-config?set=port=9000&set=debug=true&set=custom_key=custom_value")
        self.assertEqual(response_overrides.status_code, 200)
        data_overrides = response_overrides.json()
        
        self.assertEqual(data_overrides["port"], 9000) # overridden to int
        self.assertEqual(data_overrides["debug"], True) # overridden to bool
        self.assertEqual(data_overrides["custom_key"], "custom_value") # custom key coerced to string
        self.assertEqual(data_overrides["api_key"], "****") # still masked

if __name__ == "__main__":
    unittest.main()
