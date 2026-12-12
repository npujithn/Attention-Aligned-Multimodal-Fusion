import os
import csv
import openpyxl

states = [
    'Andaman and Nicobar Islands', 'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar',
    'Chandigarh', 'Chhattisgarh', 'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Goa',
    'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir', 'Jharkhand', 'Karnataka',
    'Kerala', 'Ladakh', 'Lakshadweep', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya',
    'Mizoram', 'Nagaland', 'Odisha', 'Puducherry', 'Punjab', 'Rajasthan', 'Sikkim',
    'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal'
]

dates = ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05', '2024-01-06', '2024-01-07']

scenarios = [
    {
        'id': 'exam_1',
        'name': 'Exam 1 - Acute High-Risk Outbreak Surge',
        'desc': 'High humidity, surging clinical cases, spiking respiratory search queries, dense urban exposure',
        'temp_base': 18.0, 'hum_base': 82.0, 'precip_base': 15.0,
        'new_cases_base': 450, 'case_growth': 1.18, 'active_base': 3500,
        'search_term': 'fever and breathing difficulty', 'search_base': 75, 'search_growth': 3.5,
        'density': 'High Urban Density', 'spatial_score': 0.88
    },
    {
        'id': 'exam_2',
        'name': 'Exam 2 - Moderate Surveillance & Seasonal Fluctuation',
        'desc': 'Moderate microclimate, steady baseline case counts, moderate syndromic search interest',
        'temp_base': 24.0, 'hum_base': 65.0, 'precip_base': 2.0,
        'new_cases_base': 120, 'case_growth': 1.03, 'active_base': 1100,
        'search_term': 'seasonal flu cough symptoms', 'search_base': 42, 'search_growth': 1.2,
        'density': 'Medium Urban Density', 'spatial_score': 0.58
    },
    {
        'id': 'exam_3',
        'name': 'Exam 3 - Low Risk & Controlled Recovery Phase',
        'desc': 'Dry microclimate, declining active cases, high recovery velocity, minimal symptom queries',
        'temp_base': 28.0, 'hum_base': 44.0, 'precip_base': 0.0,
        'new_cases_base': 15, 'case_growth': 0.92, 'active_base': 180,
        'search_term': 'covid booster vaccine center', 'search_base': 18, 'search_growth': -0.8,
        'density': 'Low Rural Density', 'spatial_score': 0.25
    },
    {
        'id': 'exam_4',
        'name': 'Exam 4 - Extreme Weather & Monsoonal Stress Outbreak',
        'desc': 'Severe humidity deluge (>90%), sudden localized transmission clusters, transit corridor density',
        'temp_base': 21.0, 'hum_base': 91.0, 'precip_base': 85.0,
        'new_cases_base': 280, 'case_growth': 1.15, 'active_base': 2400,
        'search_term': 'acute monsoon fever illness', 'search_base': 68, 'search_growth': 4.0,
        'density': 'Industrial Transit Hub', 'spatial_score': 0.79
    }
]

target_folders = [
    'dataset',
    'data set'
]

for base in target_folders:
    os.makedirs(base, exist_ok=True)
    for sc in scenarios:
        # Create folder variations: e.g. exam 1 and exam_1
        folder_names = [sc['id'].replace('_', ' '), sc['id']]
        for fn in folder_names:
            folder_path = os.path.join(base, fn)
            os.makedirs(folder_path, exist_ok=True)

            # 1. SENSOR DATASET
            sensor_file = os.path.join(folder_path, 'SENSOR-DATA.csv')
            with open(sensor_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['country', 'state', 'date', 'avg_temp_c', 'humidity_pct', 'precipitation_mm'])
                for d_idx, d in enumerate(dates):
                    for s in states:
                        t = round(sc['temp_base'] + (d_idx * 0.4) + ((hash(s) % 7) * 0.2), 1)
                        h = min(round(sc['hum_base'] + (d_idx * 0.8) + ((hash(s) % 5) * 0.5), 1), 99.0)
                        p = round(sc['precip_base'] + ((hash(s) % 9) * 1.5), 1)
                        writer.writerow(['India', s, d, t, h, p])

            # 2. TABULAR DATASET
            tab_file = os.path.join(folder_path, 'TABULAR-DATA.csv')
            with open(tab_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['country', 'state', 'date', 'new_cases', 'new_deaths', 'total_cases', 'total_deaths', 'active_cases', 'discharged', 'source'])
                for d_idx, d in enumerate(dates):
                    growth = (sc['case_growth'] ** d_idx)
                    for s in states:
                        factor = 1.0 + ((hash(s) % 10) / 20.0)
                        new_c = max(round(sc['new_cases_base'] * growth * factor), 0)
                        active_c = max(round(sc['active_base'] * growth * factor), 10)
                        new_d = max(round(new_c * 0.015), 0)
                        disch = round(active_c * 1.4)
                        tot_c = active_c + disch + 500000
                        tot_d = round(tot_c * 0.012)
                        writer.writerow(['India', s, d, new_c, new_d, tot_c, tot_d, active_c, disch, 'ICMR/MoHFW Public Surveillance'])

            # 3. TEXT DATASET
            text_file = os.path.join(folder_path, 'TEXT-DATA.csv')
            with open(text_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['country', 'state', 'date', 'search_term', 'search_interest'])
                for d_idx, d in enumerate(dates):
                    score = min(max(round(sc['search_base'] + (d_idx * sc['search_growth'])), 5), 100)
                    for s in states:
                        s_score = min(max(round(score + ((hash(s) % 7) - 3)), 5), 100)
                        writer.writerow(['India', s, d, sc['search_term'], s_score])

            # 4. IMAGE SPATIAL DATASET (.xlsx and .csv)
            img_csv = os.path.join(folder_path, 'IMAGE-DATA.csv')
            with open(img_csv, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['State_or_UT', 'Type', 'Country', 'OpenStreetMap_URL', 'Density_Type', 'Spatial_Score'])
                for s in states:
                    s_clean = s.replace(' ', '%20')
                    url = f'https://www.openstreetmap.org/search?query={s_clean}%2C%20India'
                    writer.writerow([s, 'State', 'India', url, sc['density'], sc['spatial_score']])

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = 'Spatial Geo-Tiles'
            ws.append(['State_or_UT', 'Type', 'Country', 'OpenStreetMap_URL', 'Density_Type', 'Spatial_Score'])
            for s in states:
                s_clean = s.replace(' ', '%20')
                url = f'https://www.openstreetmap.org/search?query={s_clean}%2C%20India'
                ws.append([s, 'State', 'India', url, sc['density'], sc['spatial_score']])
            img_xlsx = os.path.join(folder_path, 'IMAGE-DATA.xlsx')
            wb.save(img_xlsx)

print('SUCCESS: Created exam 1, exam 2, exam 3, exam 4 with 4 multimodal datasets each!')
