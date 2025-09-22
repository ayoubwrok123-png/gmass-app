from flask import Flask, render_template, request, redirect, url_for
import sqlite3, imaplib, email
from email.header import decode_header
from datetime import datetime, timedelta

app = Flask(__name__)
DB_FILE = "accounts.db"
IMAP_HOST = "imap.gmail.com"
IMAP_PORT = 993

# --- DB Helper ---
def get_accounts():
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("SELECT id, email, app_password FROM accounts")
    rows = cur.fetchall()
    con.close()
    return rows

# --- Mail Helpers ---
def clean_subject(raw_subj):
    if not raw_subj:
        return ""
    parts = decode_header(raw_subj)
    result = []
    for subj, enc in parts:
        if isinstance(subj, bytes):
            try:
                result.append(subj.decode(enc or "utf-8", errors="ignore"))
            except:
                result.append(subj.decode(errors="ignore"))
        else:
            result.append(str(subj))
    return "".join(result).strip()

def fetch_last_subjects(email_user, email_pass, days=1, limit=10):
    results = {"INBOX": [], "SPAM": []}
    folders = {
        "INBOX": "INBOX",
        "SPAM": "[Gmail]/Spam",


    }
    try:
        with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT) as imap:
            imap.login(email_user, email_pass)
            for name, path in folders.items():
                try:
                    imap.select(path, readonly=True)
                    date_since = (datetime.now() - timedelta(days=days)).strftime("%d-%b-%Y")
                    status, data = imap.search(None, f'(SINCE {date_since})')
                    if status == "OK" and data[0]:
                        ids = data[0].split()[-limit:]
                        # Reverse the order so newest emails appear first (top), oldest last (bottom)
                        ids = ids[::-1]
                        for msg_id in ids:
                            res, msg_data = imap.fetch(msg_id, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
                            if res == "OK" and msg_data and msg_data[0]:
                                if isinstance(msg_data[0], tuple) and len(msg_data[0]) > 1:
                                    msg = email.message_from_bytes(msg_data[0][1])
                                else:
                                    continue
                                results[name].append(clean_subject(msg.get("Subject")))
                except:
                    results[name].append("<error>")
            imap.logout()
    except Exception as e:
        return {"error": str(e)}
    return results

# --- Routes ---
@app.route("/")
def index():
    accounts = get_accounts()
    return render_template("index.html", accounts=accounts)

@app.route("/check/<int:acc_id>")
def check(acc_id):
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    cur.execute("SELECT email, app_password FROM accounts WHERE id=?", (acc_id,))
    row = cur.fetchone()
    con.close()
    if not row:
        return "Account not found", 404
    results = fetch_last_subjects(row[0], row[1])
    return render_template("results.html", email=row[0], results=results)

@app.route("/check_all")
def check_all():
    # Get query parameter for number of accounts to check (default: 10, max 10)
    limit = request.args.get('limit', 10, type=int)
    # Ensure we don't check more than 10 accounts at once as per requirement
    limit = min(limit, 10)
    accounts = get_accounts()[:limit]  # Limit to prevent timeout
    all_results = []
    
    for i, account in enumerate(accounts):
        acc_id, email, app_password = account
        try:
            # Add timeout and faster checking for bulk operations
            results = fetch_last_subjects(email, app_password, days=1, limit=10)
            all_results.append({
                "email": email,
                "results": results,
                "success": True
            })
        except Exception as e:
            all_results.append({
                "email": email,
                "results": {"error": str(e)},
                "success": False
            })
        
        # Show progress for long operations
        print(f"Checked account {i+1}/{len(accounts)}: {email}")
    
    return render_template("all_results.html", all_results=all_results, total_accounts=len(get_accounts()), checked_accounts=len(accounts))

@app.route("/check_selected", methods=["POST"])
def check_selected():
    # Get selected account IDs from form
    selected_ids = request.form.getlist('selected_accounts')
    
    if not selected_ids:
        return redirect(url_for('index'))
    
    # Ensure we don't check more than 10 accounts at once
    if len(selected_ids) > 10:
        return "Error: Maximum 10 accounts can be checked at once.", 400
    
    # Convert to integers
    try:
        selected_ids = [int(acc_id) for acc_id in selected_ids]
    except ValueError:
        return "Error: Invalid account IDs.", 400
    
    # Get selected accounts from database
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    placeholders = ','.join(['?' for _ in selected_ids])
    cur.execute(f"SELECT id, email, app_password FROM accounts WHERE id IN ({placeholders})", selected_ids)
    accounts = cur.fetchall()
    con.close()
    
    all_results = []
    
    for i, account in enumerate(accounts):
        acc_id, email, app_password = account
        try:
            # Add timeout and faster checking for bulk operations
            results = fetch_last_subjects(email, app_password, days=1, limit=10)
            all_results.append({
                "email": email,
                "results": results,
                "success": True
            })
        except Exception as e:
            all_results.append({
                "email": email,
                "results": {"error": str(e)},
                "success": False
            })
        
        # Show progress for long operations
        print(f"Checked account {i+1}/{len(accounts)}: {email}")
    
    return render_template("all_results.html", all_results=all_results, total_accounts=len(get_accounts()), checked_accounts=len(accounts))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
