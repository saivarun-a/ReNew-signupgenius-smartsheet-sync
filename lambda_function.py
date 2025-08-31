import requests
import json, operator
from datetime import datetime
import time
import config
from pprint import pprint

# -----------------------------
# Supporting Functions
# -----------------------------

def ss_get_sheetids():
    ss_get_sheetid_url = "https://api.smartsheet.com/2.0/sheets"
    ss_get_sheetid_response = requests.get(ss_get_sheetid_url, headers=config.ss_header).json()
    ss_main_sheetid = [x for x in ss_get_sheetid_response['data'] if x['name'] == config.ss_main_sheetname][0]['id']
    return ss_main_sheetid
def ss_get_rows(sheetid):
    print(f"Fetching rows from Sheet ID: {sheetid}")
    ss_rows_url = f"https://api.smartsheet.com/2.0/sheets/{sheetid}"
    ss_rows_response = requests.get(ss_rows_url, headers=config.ss_header)
    return ss_rows_response.json()

"""
def ss_delete_rows(sheetid, message):
    print(f"DELETING ROWS FROM {message} SHEET......")
    ss_rows_data = ss_get_rows(sheetid)
    row_id_list = [row['id'] for row in ss_rows_data['rows']]
    if not row_id_list:
        print("No rows to delete.")
        return
    ss_delete_url = f"https://api.smartsheet.com/2.0/sheets/{sheetid}/rows"
    requests.delete(ss_delete_url, headers=config.ss_header, params={'ids': ','.join(map(str, row_id_list))})
    """

def ss_get_col_ids(ss_sheetid):
    ss_get_columnids_url = f"https://api.smartsheet.com/2.0/sheets/{ss_sheetid}/columns"
    ss_get_columnids_response = requests.get(ss_get_columnids_url, headers=config.ss_header).json()
    columns = {x['title']: x['id'] for x in ss_get_columnids_response['data']}
    return {
        "name": columns[config.ss_colnames["name"]],
        "email": columns[config.ss_colnames["email"]],
        "phone": columns[config.ss_colnames["phonenumber"]],
        "skill": columns[config.ss_colnames["skill"]],
        "date": columns[config.ss_colnames["volunteerday"]],
        "slot": columns[config.ss_colnames["slot"]],
        "experience_level" : columns[config.ss_colnames["experience_level"]],
        "comments": columns[config.ss_colnames["comments"]],
        "willing2donate": columns[config.ss_colnames["willing2donate"]],
        "status": columns[config.ss_colnames["status"]]
    }

def sg_get_signups():
    sg_get_signupid_url = f"https://api.signupgenius.com/v2/k/signups/created/all/?user_key={config.sg_bearer_token}"
    sg_get_signupid_response = requests.get(sg_get_signupid_url).json()
    sg_signupid = [x for x in sg_get_signupid_response['data'] if x['title'] == config.sg_signup_title][0]['signupid']
    sg_get_signups_url = f"https://api.signupgenius.com/v2/k/signups/report/filled/{sg_signupid}/?user_key={config.sg_bearer_token}"
    sg_get_signups_response = requests.get(sg_get_signups_url).json()
    signup_data = sg_get_signups_response['data']['signup']
    signup_data.sort(key=operator.itemgetter('signedupdatestring'))
    print(f"**** {len(signup_data)} SIGNUP'S RETRIEVED FROM SIGNUPGENIUS ****")
    return signup_data

"""
def ss_add_backup(ss_main_sheetid, ss_backup_sheetid):
    print("BACKING UP DATA......")
    col_ids_main = ss_get_col_ids(ss_main_sheetid)
    col_ids_backup = ss_get_col_ids(ss_backup_sheetid)
    ss_rows_data = ss_get_rows(ss_main_sheetid)["rows"]
    ss_body = []
    for row in ss_rows_data:
        cell_map = {cell["columnId"]: cell.get("value", "") for cell in row["cells"]}
        ss_body.append({
            "toTop": True,
            "cells": [
                {"columnId": col_ids_backup["name"], "value": cell_map.get(col_ids_main["name"], "")},
                {"columnId": col_ids_backup["email"], "value": cell_map.get(col_ids_main["email"], "")},
                {"columnId": col_ids_backup["phone"], "value": cell_map.get(col_ids_main["phone"], "")},
                {"columnId": col_ids_backup["skill"], "value": cell_map.get(col_ids_main["skill"], "")},
                {"columnId": col_ids_backup["date"], "value": cell_map.get(col_ids_main["date"], "")},
                {"columnId": col_ids_backup["slot"], "value": cell_map.get(col_ids_main["slot"], "")},
                {"columnId": col_ids_backup["comments"], "value": "API Backup Successful"},
            ]
        })
    ss_api_url = f"https://api.smartsheet.com/2.0/sheets/{ss_backup_sheetid}/rows"
    ss_response = requests.post(ss_api_url, json=ss_body, headers=config.ss_header)
    print("BACKUP SUCCESSFUL" if ss_response.json().get('message') == "SUCCESS" else "BACKUP FAILED")
"""

def ss_add_signups(signup_data, ss_main_sheetid):
    col_ids = ss_get_col_ids(ss_main_sheetid)
    print("INSERTING DATA INTO ROWS......")
    ss_api_url = f"https://api.smartsheet.com/2.0/sheets/{ss_main_sheetid}/rows"
    ss_body = []
    count = 0
    for signup in signup_data:
        count += 1
        formatted_time = datetime.fromtimestamp(int(signup["startdate"])).strftime('%Y-%m-%d')
        print(f'{count}: {signup["firstname"]} {signup["lastname"]} {signup["email"]} {formatted_time} {signup["item"]}')
        formatted_date = datetime.fromtimestamp(int(signup["startdate"])).strftime('%Y-%m-%d')
        formatted_phone = ''.join(filter(str.isdigit, signup["phone"]))
        # skills = signup["customfields"][0]["value"]
        skills = next((f["value"] for f in signup["customfields"] if f["customfieldid"] == 5476010), "")
        experience_level = next((f["value"] for f in signup["customfields"] if f["customfieldid"] == 5620819), "")
        willing2donate = next((f["value"] for f in signup["customfields"] if f["customfieldid"] == 5476028), "")
        ss_body.append({
            "toTop": True,
            "cells": [
                {"columnId": col_ids["name"], "value": f'{signup["firstname"]} {signup["lastname"]}'},
                {"columnId": col_ids["email"], "value": signup["email"]},
                {"columnId": col_ids["date"], "value": formatted_date},
                {"columnId": col_ids["phone"], "value": formatted_phone},
                {"columnId": col_ids["status"], "value": signup["status"]},
                {"columnId": col_ids["skill"], "value": skills},
                {"columnId": col_ids["experience_level"], "value": experience_level},
                {"columnId": col_ids["comments"], "value": signup["comment"]},
                {"columnId":col_ids["willing2donate"], "value": willing2donate},
                {"columnId": col_ids["slot"], "value": signup["item"]}
            ]
        })
    ss_response = requests.post(ss_api_url, json=ss_body, headers=config.ss_header)
    print("ROWS INSERTION SUCCESSFUL" if ss_response.json().get('message') == "SUCCESS" else "ROWS INSERTION FAILED")

# -----------------------------
# NEW SYNC LOGIC
# -----------------------------

def parse_ss_rows(ss_rows_data, col_ids):
    ss_data, ss_row_map = {}, {}
    today = datetime.today().date()
    for row in ss_rows_data["rows"]:
        cell_map = {cell["columnId"]: cell.get("value", "") for cell in row["cells"]}
        key = (cell_map.get(col_ids["email"], "").lower(), cell_map.get(col_ids["date"], ""))
        row_status = cell_map.get(col_ids["status"], "")
        if key[1]!='' and row_status!='Deleted':
            key_date = datetime.strptime(key[1], '%Y-%m-%d').date()
            # Compare the dates
            if all(key) and key_date >= today:
                ss_data[key] = cell_map
                ss_row_map[key] = row["id"]
    return ss_data, ss_row_map

def parse_signup_data(signup_data):
    sg_data = {}
    for s in signup_data:
        key = (s.get("email", "").lower(), datetime.fromtimestamp(s["startdate"]).strftime('%Y-%m-%d'))
        sg_data[key] = s
    return sg_data

def compare_records(sg_data, ss_data, ss_row_map, col_ids):
    new_records, updated_records, deleted_records = [], [], []
    for key, sg in sg_data.items():
        if key not in ss_data:
            sg["status"] = "New"
            new_records.append(sg)
        else:
            ss = ss_data[key]
            row_id = ss_row_map[key]
            changes = []
            full_name = f"{sg['firstname']} {sg['lastname']}".strip()
            phone = ''.join(filter(str.isdigit, sg["phone"]))
            skill = next((f["value"] for f in sg["customfields"] if f["customfieldid"] == 5476010), "")
            experience_level = next((f["value"] for f in sg["customfields"] if f["customfieldid"] == 5620819), "")
            willing2donate = next((f["value"] for f in sg["customfields"] if f["customfieldid"] == 5476028), "")
            current_values = {
                col_ids["name"]: full_name,
                col_ids["email"]: sg["email"].lower(),
                col_ids["phone"]: phone,
                col_ids["skill"]: skill,
                col_ids["experience_level"]: experience_level,
                col_ids["willing2donate"]: willing2donate,
                col_ids["date"]: datetime.fromtimestamp(sg["startdate"]).strftime('%Y-%m-%d'),
                col_ids["slot"]: sg["item"],
                col_ids["comments"]: sg["comment"]
            }
            for col_id, new_val in current_values.items():
                if str(ss.get(col_id, "")).strip() != str(new_val).strip():
                    changes.append({"columnId": col_id, "value": new_val})
            if changes:
                changes.append({"columnId": col_ids["status"], "value": "Updated"})
                updated_records.append({"rowId": row_id, "cells": changes, "name": current_values[col_ids["name"]], "email": current_values[col_ids["email"]], "date":current_values[col_ids["date"]], "slot":current_values[col_ids["slot"]]})
    for key in ss_data:
        if key not in sg_data:
            deleted_records.append({"rowId": ss_row_map[key], "cells": [{"columnId": col_ids["status"], "value": "Deleted"}], "key": key})
            print(key)
    return new_records, updated_records, deleted_records

def compare_and_sync_signups(signup_data, ss_main_sheetid):
    col_ids = ss_get_col_ids(ss_main_sheetid)
    today = datetime.today().date()
   
    future_signups = [s for s in signup_data if  datetime.strptime(s["startdatestring"].split(' ')[0], "%Y-%m-%d").date() >= today]
    sg_data = parse_signup_data(future_signups)
    ss_rows_data = ss_get_rows(ss_main_sheetid)
    ss_data, ss_row_map = parse_ss_rows(ss_rows_data, col_ids)

    new_records, updated_records, deleted_records = compare_records(sg_data, ss_data, ss_row_map, col_ids)

    if new_records:
        print(f"🟢 Adding {len(new_records)} new record(s)...")
        ss_add_signups(new_records, ss_main_sheetid)
    if updated_records:
        print(f"🟡 Updating {len(updated_records)} record(s)...")
        ss_api_url = f"https://api.smartsheet.com/2.0/sheets/{ss_main_sheetid}/rows"
        count = 0
        for u in updated_records:
            count += 1
            body = [{"id": u["rowId"], "cells": u["cells"]}]
            print(f'{count}: {u["name"]} {u["email"]} {u["date"]} {u["slot"]}')
        requests.put(ss_api_url, headers=config.ss_header, json=body)
    if deleted_records:
        print(f"🔴 {len(deleted_records)} future records in SmartSheet not found in SignUpGenius")
        ss_delete_url = f"https://api.smartsheet.com/2.0/sheets/{ss_main_sheetid}/rows"
        count = 0
        for d in deleted_records:
            count += 1
            body = [{"id": d["rowId"],  "cells": d["cells"]}]
            print(f'{count}: {d["key"]}')

        requests.put(ss_delete_url, headers=config.ss_header, json=body)

# -----------------------------
# Entry Point
# -----------------------------

def lambda_handler(event, context):
    ss_main_sheetid = ss_get_sheetids()
    signup_data = sg_get_signups()
    # ss_delete_rows(ss_backup_sheetid, config.ss_backup_sheetname)
    # ss_add_backup(ss_main_sheetid, ss_backup_sheetid)
    compare_and_sync_signups(signup_data, ss_main_sheetid)
    return {
        "statusCode": 200,
        "headers": {
            "Content-Type": "text/html"
        },
        "body": "<html><body><h1>Volunteer Shifts Imported</h1><p>Your request has been processed.</p></body></html>"
    }
# if __name__ == "__main__":
#     event = []
#     context = []
#     lambda_handler(event, context)
