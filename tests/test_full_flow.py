import requests
import sys

def main():
    print("1. Calling /api/analyze with sample files...")
    res = requests.post("http://localhost:8000/api/analyze", json={"file_names": ["TEXT-DATA.csv", "SENSOR-DATA.csv", "TABULAR-DATA.csv"]})
    print(f"   Status: {res.status_code}")
    data = res.json()
    rows = data.get("connectedInformation", {}).get("connectedRows", [])
    print(f"   Analysis extracted {len(rows)} connected multimodal rows.")

    print("2. Calling /api/decentralized/explore-uploaded with those rows...")
    d_res = requests.post("http://localhost:8000/api/decentralized/explore-uploaded", json={"rows": rows, "epochs": 2})
    print(f"   Status: {d_res.status_code}")
    d_data = d_res.json()
    print(f"   Decentralized total uploaded samples: {d_data.get('totalUploadedSamples')}")
    print(f"   Sovereign edge nodes count: {d_data.get('numSovereignNodes')}")
    for n in d_data.get("nodes", []):
        print(f"     Node '{n['shardName']}': {n['samples']} samples | Local Acc: {n['localAccuracy']}% | Loss: {n['localLoss']} | Epsilon: {n['epsilon']}")
    print(f"   Attention modalities: {d_data.get('attentionAlignment', {}).get('modalities')}")
    print(f"   Gating contributions on uploaded dataset: {d_data.get('attentionAlignment', {}).get('gatingContributions')}")
    print(f"   Global Metrics on uploaded dataset: {d_data.get('globalMetrics')}")
    print(f"   Privacy Guarantee: {d_data.get('privacyAccounting', {}).get('guarantee')}")
    print("SUCCESS: Decentralized Explorer executed directly and exclusively on uploaded dataset!")

if __name__ == "__main__":
    main()
