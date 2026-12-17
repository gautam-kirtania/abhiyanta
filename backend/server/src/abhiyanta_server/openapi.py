"""Print the API schema. The web app's types are generated from it."""

import json

from abhiyanta_server.app import create_app

if __name__ == "__main__":
    print(json.dumps(create_app().openapi(), indent=2))
