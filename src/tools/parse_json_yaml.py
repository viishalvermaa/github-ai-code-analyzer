import json
import yaml

def parse_json_yaml(raw: str) -> str:
    try:
        data=json.loads(raw)
        return json.dumps(data, indent=2)[:3000]
    except:
        pass

    try:
        data=yaml.safe_load(raw)
        return yaml.dump(data)[:3000]
    except:
        pass

    return raw[:2000]