import sqlite3
import sys
from pathlib import Path

if len(sys.argv) < 2:
    print("Usage: reactivate_user.py <username>")
    sys.exit(2)

username = sys.argv[1]
workspace = Path(__file__).resolve().parent.parent
candidates = [workspace / "db.sqlite3", workspace / "bhumi_eaims" / "db.sqlite3"]

found_any = False

for db in candidates:
    if not db.exists():
        continue
    print(f"Checking database: {db}")
    conn = sqlite3.connect(str(db))
    cur = conn.cursor()
    # Try custom accounts_user table
    try:
        cur.execute("SELECT rowid, * FROM accounts_user WHERE username=?", (username,))
        row = cur.fetchone()
        if row:
            print(f"Found user in accounts_user (db={db}):", row)
            try:
                cur.execute("UPDATE accounts_user SET status='ACTIVE' WHERE username=?", (username,))
                # If is_active column exists, set it
                try:
                    cur.execute("UPDATE accounts_user SET is_active=1 WHERE username=?", (username,))
                except sqlite3.OperationalError:
                    pass
                conn.commit()
                print("Reactivated user in accounts_user.")
                found_any = True
            except Exception as e:
                print("Failed to update accounts_user:", e)
        else:
            # Try default auth_user
            cur.execute("SELECT rowid, * FROM auth_user WHERE username=?", (username,))
            row2 = cur.fetchone()
            if row2:
                print(f"Found user in auth_user (db={db}):", row2)
                try:
                    cur.execute("UPDATE auth_user SET is_active=1 WHERE username=?", (username,))
                    conn.commit()
                    print("Reactivated user in auth_user.")
                    found_any = True
                except Exception as e:
                    print("Failed to update auth_user:", e)
            else:
                print("User not found in this DB.")
    except sqlite3.OperationalError as e:
        print(f"accounts_user table not present in {db}: {e}")
        # fallback to auth_user
        try:
            cur.execute("SELECT rowid, * FROM auth_user WHERE username=?", (username,))
            row2 = cur.fetchone()
            if row2:
                print(f"Found user in auth_user (db={db}):", row2)
                try:
                    cur.execute("UPDATE auth_user SET is_active=1 WHERE username=?", (username,))
                    conn.commit()
                    print("Reactivated user in auth_user.")
                    found_any = True
                except Exception as e:
                    print("Failed to update auth_user:", e)
            else:
                print("User not found in this DB.")
        except Exception as e2:
            print(f"Error querying auth_user in {db}: {e2}")
    finally:
        conn.close()

if not found_any:
    print("User not found in any checked databases.")
else:
    print("Done.")
