import os
import csv
from datetime import datetime

class AttendanceMarker:
    def __init__(self, attendance_dir='attendance'):
        self.attendance_dir = attendance_dir
        if not os.path.exists(self.attendance_dir):
            os.makedirs(self.attendance_dir)
            
        self.date_str = datetime.now().strftime("%Y-%m-%d")
        self.file_path = os.path.join(self.attendance_dir, f"attendance_{self.date_str}.csv")
        self.headers = ['Name', 'Date', 'Time', 'Status']
        self.marked_today = set()
        
        self._initialize_csv()
        self._load_existing_records()

    def _initialize_csv(self):
        """
        Creates today's CSV file with headers if it does not exist.
        """
        if not os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(self.headers)
                print(f"[INFO] Created new attendance log file: {self.file_path}")
            except Exception as e:
                print(f"[ERROR] Failed to initialize CSV file: {e}")

    def _load_existing_records(self):
        """
        Reads today's CSV file and loads already marked attendees
        into self.marked_today to prevent duplicates on program restart.
        """
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('Name'):
                            self.marked_today.add(row['Name'])
                print(f"[INFO] Loaded {len(self.marked_today)} pre-existing attendance records for today.")
            except Exception as e:
                print(f"[ERROR] Failed to load existing records: {e}")

    def mark_present(self, name):
        """
        Marks a person as present. 
        Appends to CSV if they haven't been marked yet.
        Returns True if marked successfully, False if already marked.
        """
        # Ensure we are using the correct date file if the day rolled over while running
        current_date_str = datetime.now().strftime("%Y-%m-%d")
        if current_date_str != self.date_str:
            self.date_str = current_date_str
            self.file_path = os.path.join(self.attendance_dir, f"attendance_{self.date_str}.csv")
            self.marked_today = set()
            self._initialize_csv()

        if name in self.marked_today:
            return False

        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        
        try:
            with open(self.file_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([name, self.date_str, time_str, 'Present'])
            self.marked_today.add(name)
            print(f"[ATTENDANCE] Marked {name} present at {time_str}")
            return True
        except Exception as e:
            print(f"[ERROR] Failed to write attendance for {name}: {e}")
            return False

    def reset_attendance(self):
        """
        Resets today's attendance. Backs up current file,
        creates a clean file, and clears the memory list.
        """
        if os.path.exists(self.file_path) and len(self.marked_today) > 0:
            now_str = datetime.now().strftime("%H%M%S")
            backup_path = os.path.join(self.attendance_dir, f"attendance_{self.date_str}_backup_{now_str}.csv")
            try:
                os.rename(self.file_path, backup_path)
                print(f"[INFO] Existing attendance file backed up to: {backup_path}")
            except Exception as e:
                print(f"[WARNING] Failed to backup attendance file: {e}")
        
        self.marked_today.clear()
        self._initialize_csv()
        print("[INFO] Today's attendance session has been reset.")

    def get_marked_count(self):
        """
        Returns the number of attendees marked today.
        """
        return len(self.marked_today)

    def get_marked_names(self):
        """
        Returns a list of names marked today.
        """
        return list(self.marked_today)
