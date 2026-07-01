import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import pandas as pd

def setup_directories():
    """
    Creates the necessary directories if they do not exist:
    - dataset/ for known face images
    - attendance/ for daily attendance logs
    - encodings/ for storing pickle file
    """
    dirs = ['dataset', 'attendance', 'encodings']
    for d in dirs:
        if not os.path.exists(d):
            os.makedirs(d)
            print(f"[INFO] Created directory: {d}")
        else:
            print(f"[INFO] Directory already exists: {d}")

def generate_attendance_report(date_str=None):
    """
    Generates an attendance summary report from a CSV file.
    If date_str is provided (YYYY-MM-DD), it looks for that specific file.
    Otherwise, it looks at the latest attendance file.
    """
    attendance_dir = 'attendance'
    if not os.path.exists(attendance_dir):
        print(f"[WARNING] Attendance directory '{attendance_dir}' does not exist.")
        return None

    if date_str:
        file_path = os.path.join(attendance_dir, f"attendance_{date_str}.csv")
    else:
        # Find the latest CSV file
        csv_files = [f for f in os.listdir(attendance_dir) if f.startswith('attendance_') and f.endswith('.csv')]
        if not csv_files:
            print("[WARNING] No attendance records found to generate report.")
            return None
        csv_files.sort()  # Sorts chronologically by YYYY-MM-DD
        file_path = os.path.join(attendance_dir, csv_files[-1])

    if not os.path.exists(file_path):
        print(f"[WARNING] Attendance file not found: {file_path}")
        return None

    try:
        df = pd.read_csv(file_path)
        if df.empty:
            print(f"[INFO] Attendance file {file_path} is empty.")
            return df
        
        print(f"\n--- Attendance Summary Report ({os.path.basename(file_path)}) ---")
        print(f"Total Records: {len(df)}")
        print(df.to_string(index=False))
        print("---------------------------------------------------\n")
        return df
    except Exception as e:
        print(f"[ERROR] Failed to generate report: {e}")
        return None

def send_attendance_email(sender_email, sender_password, receiver_email, subject, body_text):
    """
    Sends an email notification using SMTP.
    Works well with Gmail or other custom SMTP servers.
    Note: For Gmail, an App Password might be required.
    """
    try:
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = receiver_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body_text, 'plain'))
        
        # Using Gmail's SMTP server on port 587
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print(f"[SUCCESS] Email sent successfully to {receiver_email}")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")
        return False

def export_to_google_sheets(csv_file_path, credentials_json_path, sheet_name):
    """
    Exports a local CSV attendance file to Google Sheets using the gspread library.
    Requires:
    1. A service account JSON file from Google Cloud Console.
    2. Sharing the target Google Sheet with the client_email in the JSON.
    """
    try:
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials
        
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_json_path, scope)
        client = gspread.authorize(creds)
        
        # Open the spreadsheet
        sheet = client.open(sheet_name).sheet1
        
        # Read local CSV
        df = pd.read_csv(csv_file_path)
        
        # Clear existing sheet and write new data (including headers)
        sheet.clear()
        sheet.update([df.columns.values.tolist()] + df.values.tolist())
        print(f"[SUCCESS] Exported {csv_file_path} to Google Sheet '{sheet_name}'")
        return True
    except ImportError:
        print("[WARNING] gspread or oauth2client is not installed. Run 'pip install gspread oauth2client'.")
        return False
    except Exception as e:
        print(f"[ERROR] Google Sheets export failed: {e}")
        return False
