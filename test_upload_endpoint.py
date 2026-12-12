import urllib.request
import mimetypes
import os
import json
import uuid

def post_multipart(url, files):
    boundary = uuid.uuid4().hex
    body = bytearray()
    for filepath in files:
        filename = os.path.basename(filepath)
        content_type = mimetypes.guess_type(filepath)[0] or 'application/octet-stream'
        body.extend(f'--{boundary}\r\n'.encode('utf-8'))
        body.extend(f'Content-Disposition: form-data; name="files"; filename="{filename}"\r\n'.encode('utf-8'))
        body.extend(f'Content-Type: {content_type}\r\n\r\n'.encode('utf-8'))
        with open(filepath, 'rb') as f:
            body.extend(f.read())
        body.extend(b'\r\n')
    body.extend(f'--{boundary}--\r\n'.encode('utf-8'))

    req = urllib.request.Request(url, data=bytes(body), headers={
        'Content-Type': f'multipart/form-data; boundary={boundary}',
        'Content-Length': str(len(body))
    })
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode('utf-8'))

if __name__ == '__main__':
    # Test 1: Uploading only SENSOR-COVID.csv
    res1 = post_multipart('http://localhost:8000/api/upload-and-analyze', ['dataset/SENSOR-COVID.csv'])
    print('=== CASE 1: 1 File Uploaded (Sensor only) ===')
    print('Risk:', res1['riskLevel'])
    print('Modalities:', [m['name'] + ' (' + str(m['percentage']) + '%)' for m in res1['modalityContributions']])
    print('Attention Matrix size:', len(res1['attentionMatrix']))
    print('Quality Score:', res1['qualityScore'], '%')

    # Test 2: Uploading SENSOR + TABULAR
    res2 = post_multipart('http://localhost:8000/api/upload-and-analyze', ['dataset/SENSOR-COVID.csv', 'dataset/TABULAR-COVID.csv'])
    print('\n=== CASE 2: 2 Separate Files Uploaded (Sensor + Tabular) ===')
    print('Risk:', res2['riskLevel'])
    print('Modalities:', [m['name'] + ' (' + str(m['percentage']) + '%)' for m in res2['modalityContributions']])
    print('Attention Pairs:', [p['source'] + ' <-> ' + p['target'] for p in res2['attentionMatrix']])
    print('Records Analyzed:', res2['recordsAnalyzed'])

    # Test 3: Uploading 4 Files
    res3 = post_multipart('http://localhost:8000/api/upload-and-analyze', [
        'dataset/SENSOR-COVID.csv', 'dataset/TABULAR-COVID.csv', 'dataset/TEXT-COVID.csv', 'dataset/IMAGE-COVID.xlsx'
    ])
    print('\n=== CASE 3: 4 Separate Files Uploaded ===')
    print('Risk:', res3['riskLevel'], '| Confidence:', res3['confidence'], '%')
    print('Modalities:', [m['name'] + ' (' + str(m['percentage']) + '%)' for m in res3['modalityContributions']])
    print('Attention Pairs Count:', len(res3['attentionMatrix']))
