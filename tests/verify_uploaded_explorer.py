import requests
import json

def test_uploaded_explorer():
    print("Testing /api/analyze...")
    res = requests.post(
        "http://localhost:8000/api/analyze",
        json={"file_names": ["TEXT-DATA.csv", "SENSOR-DATA.csv", "TABULAR-DATA.csv"]}
    )
    assert res.status_code == 200, f"Analyze failed with status {res.status_code}"
    analysis = res.json()
    rows = analysis.get("connectedInformation", {}).get("connectedRows", [])
    print(f"-> Analyze returned {len(rows)} connected rows.")

    print("Testing /api/decentralized/explore-uploaded...")
    dec_res = requests.post(
        "http://localhost:8000/api/decentralized/explore-uploaded",
        json={"rows": rows, "epochs": 2}
    )
    assert dec_res.status_code == 200, f"Decentralized explorer failed with status {dec_res.status_code}"
    dec_data = dec_res.json()
    print("-> Success:", dec_data.get("success"))
    print("-> Total Uploaded Samples:", dec_data.get("totalUploadedSamples"))
    print("-> Num Sovereign Nodes:", dec_data.get("numSovereignNodes"))
    for node in dec_data.get("nodes", []):
        print(f"   * {node['shardName']}: {node['samples']} samples (Train: {node['trainSamples']}, Test: {node['testSamples']}) | Acc: {node['localAccuracy']}% | Loss: {node['localLoss']}")
    print("-> Attention Modalities:", dec_data.get("attentionAlignment", {}).get("modalities"))
    print("-> Gating Contributions:", dec_data.get("attentionAlignment", {}).get("gatingContributions"))
    print("-> Global Metrics:", dec_data.get("globalMetrics"))
    print("-> Privacy Guarantee:", dec_data.get("privacyAccounting", {}).get("guarantee"))
    print("-> Data Leakage:", dec_data.get("privacyAccounting", {}).get("dataLeakageBytes"), "bytes")
    print("ALL TESTS PASSED!")

if __name__ == "__main__":
    test_uploaded_explorer()
