import os
import sys
from pathlib import Path
from getpass import getpass
import pandas as pd
from tabulate import tabulate
import logging
from actors import Admin  


logger = logging.getLogger(__name__)


class CLIMenu:
    """Interactive CLI menu for the grade management system"""
    
    def __init__(self, professor, server, admin, public_key, secret_key):
        self.professor = professor
        self.server = server
        self.admin = admin
        self.public_key = public_key
        self.secret_key = secret_key
        self.encrypted_grades = []
        self.csv_path = None
        self.encrypted_avg_result = None 
        
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_header(self):
        """Print application header"""
        self.clear_screen()
        print("\n" + "="*70)
        print("🔐 HOMOMORPHIC ENCRYPTION: Grade Management System")
        print("="*70 + "\n")
    
    def print_menu(self):
        """Display main menu"""
        print("📋 MAIN MENU")
        print("-" * 70)
        print("  1. 📝 Enter grades manually (encrypted)")
        print("  2. 📂 Load grades from CSV file")
        print("  3. 👁️  Display encrypted data (verify unreadable)")
        print("  4. 📊 Compute statistics on encrypted data")
        print("  5. 🔓 Decrypt statistics (requires secret key)")
        print("  6. 📈 Generate visualization (requires decrypted average)")
        print("  7. 📄 Generate privacy-preserving report")
        print("  8. 🔍 View noise monitoring log")
        print("  9. 🚪 Exit")
        print("-" * 70)
        
    def manual_grade_entry(self):
        """Option 1: Manual grade entry"""
        self.print_header()
        print("📝 MANUAL GRADE ENTRY")
        print("-" * 70)
        
        # Get professor info
        prof_name = input("  Enter professor name: ").strip()
        course_name = input("  Enter course name: ").strip()
        
        if not prof_name or not course_name:
            print("  ❌ Professor and course names cannot be empty!")
            input("\n  Press Enter to continue...")
            return
        
        # Update professor info
        self.professor.name = prof_name
        self.professor.course = course_name
        
        print(f"\n  ✓ Professor: {prof_name}")
        print(f"  ✓ Course: {course_name}\n")
        print("  Enter student grades (type 'done' when finished):")
        print("-" * 70)
        
        students_data = []
        student_count = 1
        
        while True:
            print(f"\n  Student #{student_count}:")
            student_id = input("    Student ID (or 'done'): ").strip()
            
            if student_id.lower() == 'done':
                break
            
            student_name = input("    Student Name: ").strip()
            
            try:
                grade = float(input("    Grade (0-20): ").strip())
                
                if not (0 <= grade <= 20):
                    print("    ❌ Grade must be between 0 and 20!")
                    continue
                
                students_data.append({
                    'student_id': student_id,
                    'student_name': student_name,
                    'grade': grade,
                    'course': course_name
                })
                
                print(f"    ✅ Added: {student_name} - Grade: {grade}")
                student_count += 1
                
            except ValueError:
                print("    ❌ Invalid grade! Please enter a number.")
        
        if not students_data:
            print("\n  ⚠️  No students added!")
            input("\n  Press Enter to continue...")
            return
        
        # Save to temporary CSV
        self.csv_path = Path(__file__).parent.parent / "temp_grades.csv"
        df = pd.DataFrame(students_data)
        df.to_csv(self.csv_path, index=False)
        
        # Load and encrypt
        self.professor.load_grades_from_csv(self.csv_path)
        self.encrypted_grades = self.professor.encrypt_all_grades(self.public_key)
        self.server.receive_encrypted_grades(self.encrypted_grades)
        
        print(f"\n  ✅ Successfully encrypted {len(students_data)} grades!")
        print(f"  💾 Data saved to: {self.csv_path}")
        
        input("\n  Press Enter to continue...")
    
    def load_from_csv(self):
        """Option 2: Load grades from CSV"""
        self.print_header()
        print("📂 LOAD GRADES FROM CSV")
        print("-" * 70)
        
        default_path = Path(__file__).parent.parent / "grades.csv"
        print(f"  Default path: {default_path}")
        csv_input = input(f"  Enter CSV path (or press Enter for default): ").strip()
        
        self.csv_path = Path(csv_input) if csv_input else default_path
        
        if not self.csv_path.exists():
            print(f"\n  ❌ File not found: {self.csv_path}")
            input("\n  Press Enter to continue...")
            return
        
        try:
            # Load data
            students_df = self.professor.load_grades_from_csv(self.csv_path)
            
            # Get course from CSV or ask user
            if 'course' in students_df.columns and not students_df['course'].isna().all():
                self.professor.course = students_df['course'].iloc[0]
            else:
                self.professor.course = input("  Enter course name: ").strip()
            
            # Encrypt grades
            self.encrypted_grades = self.professor.encrypt_all_grades(self.public_key)
            self.server.receive_encrypted_grades(self.encrypted_grades)
            
            print(f"\n  ✅ Loaded {len(students_df)} student records")
            print(f"  ✅ Course: {self.professor.course}")
            print(f"  ✅ All grades encrypted and stored on server")
            
        except Exception as e:
            print(f"\n  ❌ Error loading CSV: {e}")
        
        input("\n  Press Enter to continue...")
    
    def display_encrypted_data(self):
        """Option 3: Display encrypted data"""
        self.print_header()
        print("👁️  ENCRYPTED DATA DISPLAY")
        print("-" * 70)
        
        if not self.encrypted_grades:
            print("  ⚠️  No encrypted data available!")
            print("  Please load or enter grades first (Options 1 or 2)")
            input("\n  Press Enter to continue...")
            return
        
        print(f"  📦 Total encrypted records: {len(self.encrypted_grades)}\n")
        
        # Display first few encrypted records
        print("  Sample Encrypted Records (First 3):")
        print("-" * 70)
        
        for i, record in enumerate(self.encrypted_grades[:3], 1):
            print(f"\n  Record #{i}:")
            print(f"    Student ID: {record['student_id']}")
            print(f"    Student Name: {record['student_name']}")
            print(f"    Course: {record['course']}")
            print(f"    Encrypted Grade (first 100 chars):")
            
            # Show raw ciphertext representation (unreadable)
            enc_grade_repr = str(record['encrypted_grade'])[:100]
            print(f"      {enc_grade_repr}...")
            print(f"    Type: {type(record['encrypted_grade']).__name__}")
        
        print("\n" + "-" * 70)
        print("  🔒 Notice: Grades are completely encrypted and unreadable!")
        print("  🔒 Server cannot access plaintext values without secret key")
        
        input("\n  Press Enter to continue...")
    
    def compute_statistics(self):
        """Option 4: Compute statistics on encrypted data (NO DECRYPTION)"""
        self.print_header()
        print("📊 COMPUTE ENCRYPTED STATISTICS")
        print("-" * 70)
        
        if not self.server.encrypted_database:
            print("  ⚠️  No encrypted data on server!")
            print("  Please load or enter grades first (Options 1 or 2)")
            input("\n  Press Enter to continue...")
            return
        
        print(f"  Computing average on {len(self.server.encrypted_database)} encrypted grades...")
        print("  ⏳ Processing homomorphic operations...\n")
        
        try:
            encrypted_avg = self.server.compute_encrypted_average()
            
            print("  ✅ Encrypted average computed successfully!")
            print("  🔒 Result remains ENCRYPTED (server cannot read it)\n")
            
            # Show noise monitoring log
            print("  📊 Noise Monitoring Log:")
            for log_entry in self.server.get_operation_log():
                print(f"     {log_entry['status']}")
            
            # Display encrypted result (unreadable)
            print(f"\n  {'='*70}")
            print(f"  🔐 ENCRYPTED RESULT (First 150 chars):")
            print(f"  {'='*70}")
            encrypted_repr = str(encrypted_avg)[:150]
            print(f"  {encrypted_repr}...")
            print(f"\n  Type: {type(encrypted_avg).__name__}")
            print(f"  {'='*70}")
            
            print("\n  ℹ️  To decrypt this result, use Option 5 with secret key path")
            
            # Store for later decryption
            self.encrypted_avg_result = encrypted_avg
            
        except Exception as e:
            print(f"\n  ❌ Error computing statistics: {e}")
        
        input("\n  Press Enter to continue...")
    
    def decrypt_statistics(self):
        """Option 5: Decrypt statistics with secret key path"""
        self.print_header()
        print("🔓 DECRYPT STATISTICS")
        print("-" * 70)
        
        if not hasattr(self, 'encrypted_avg_result'):
            print("  ⚠️  No encrypted statistics available!")
            print("  Please compute statistics first (Option 4)")
            input("\n  Press Enter to continue...")
            return
        
        # Prompt for secret key path
        print("  🔐 Secret key required to decrypt statistics\n")
        default_key_path = Path(__file__).parent.parent / "secure_keys" / "default_secret.key.enc"
        print(f"  Default secret key path: {default_key_path}")
        key_input = input(f"  Enter secret key path (or press Enter for default): ").strip()
        
        secret_key_path = Path(key_input) if key_input else default_key_path
        
        if not secret_key_path.exists():
            print(f"\n  ❌ Secret key not found: {secret_key_path}")
            input("\n  Press Enter to continue...")
            return
        
        try:
            # Load key from file
            from key_manager import SecureKeyManager
            key_manager = SecureKeyManager()
            key_id = secret_key_path.stem.replace("_secret.key", "")
            loaded_secret_key = key_manager.load_keys(key_id=key_id)
            
            temp_admin = Admin(name="Authorized User", secret_key=loaded_secret_key)
            decrypted_avg = temp_admin.decrypt_average(self.encrypted_avg_result)
            
            print(f"  {'='*70}")
            print(f"  ✅ DECRYPTED AVERAGE: {decrypted_avg:.2f}")
            print(f"  {'='*70}")
            
            # Verification
            if self.professor.students_data is not None:
                import numpy as np
                plain_avg = np.mean(self.professor.students_data['grade'].values)
                error = abs(decrypted_avg - plain_avg)
                
                print(f"\n  📋 Verification:")
                print(f"     Plaintext average:  {plain_avg:.4f}")
                print(f"     Encrypted average:  {decrypted_avg:.4f}")
                print(f"     Absolute error:     {error:.6f}")
                print(f"     {'✅ PASSED' if error < 0.1 else '⚠️  High error'}")
                
        except Exception as e:
            print(f"\n  ❌ Error decrypting: {e}")
        
        input("\n  Press Enter to continue...")
    
    def generate_report(self):
        """Option 6: Generate privacy-preserving report (updated numbering)"""
        self.print_header()
        print("📄 GENERATE PRIVACY-PRESERVING REPORT")
        print("-" * 70)
        
        if not self.server.encrypted_database:
            print("  ⚠️  No encrypted data available!")
            input("\n  Press Enter to continue...")
            return
        
        # Check if we have decrypted average
        if not hasattr(self, 'encrypted_avg_result'):
            print("  ⚠️  Please compute statistics first (Option 4)")
            input("\n  Press Enter to continue...")
            return
        
        try:
            # Ask for secret key to decrypt
            print("  🔐 Secret key required to generate report\n")
            default_key_path = Path(__file__).parent.parent / "secure_keys" / "default_secret.key.enc"
            print(f"  Default secret key path: {default_key_path}")
            key_input = input(f"  Enter secret key path (or press Enter for default): ").strip()
            
            secret_key_path = Path(key_input) if key_input else default_key_path
            
            if not secret_key_path.exists():
                print(f"\n  ❌ Secret key not found: {secret_key_path}")
                input("\n  Press Enter to continue...")
                return
            
            # Load key
            from key_manager import SecureKeyManager
            key_manager = SecureKeyManager()
            key_id = secret_key_path.stem.replace("_secret.key", "")
            loaded_secret_key = key_manager.load_keys(key_id=key_id)  # ✅ Single return value
            
            temp_admin = Admin(name="Report Generator", secret_key=loaded_secret_key)
            
            # Decrypt average
            decrypted_avg = temp_admin.decrypt_average(self.encrypted_avg_result)
            
            # Generate report
            report = temp_admin.generate_report(
                course=self.professor.course,
                decrypted_average=decrypted_avg,
                num_students=len(self.server.encrypted_database)
            )
            
            print(report)
            
            # Save to file
            report_path = Path(__file__).parent.parent / "results" / "report.txt"
            report_path.parent.mkdir(exist_ok=True)
            
            with open(report_path, 'w') as f:
                f.write(report)
            
            print(f"  💾 Report saved to: {report_path}")
            
        except Exception as e:
            print(f"\n  ❌ Error generating report: {e}")
        
        input("\n  Press Enter to continue...")
    
    def view_noise_log(self):
        """Option 7: View noise monitoring log (updated numbering)"""
        self.print_header()
        print("🔍 NOISE MONITORING LOG")
        print("-" * 70)
        
        operation_log = self.server.get_operation_log()
        
        if not operation_log:
            print("  ⚠️  No operations performed yet!")
            input("\n  Press Enter to continue...")
            return
        
        print(f"  Total operations: {len(operation_log)}\n")
        
        for i, log_entry in enumerate(operation_log, 1):
            print(f"  {i}. {log_entry['operation']}: {log_entry['status']}")
        
        input("\n  Press Enter to continue...")
        
    def generate_visualization(self):
        """Option 6: Generate visualization"""
        self.print_header()
        print("📈 GENERATE VISUALIZATION")
        print("-" * 70)
        
        if not self.server.encrypted_database:
            print("  ⚠️  No encrypted data available!")
            input("\n  Press Enter to continue...")
            return
        
        if not hasattr(self, 'encrypted_avg_result'):
            print("  ⚠️  Please compute statistics first (Option 4)")
            input("\n  Press Enter to continue...")
            return
        
        # Need secret key to decrypt for visualization
        print("  🔐 Secret key required to decrypt average for visualization\n")
        default_key_path = Path(__file__).parent.parent / "secure_keys" / "default_secret.key.enc"
        print(f"  Default secret key path: {default_key_path}")
        key_input = input(f"  Enter secret key path (or press Enter for default): ").strip()
        
        secret_key_path = Path(key_input) if key_input else default_key_path
        
        if not secret_key_path.exists():
            print(f"\n  ❌ Secret key not found: {secret_key_path}")
            input("\n  Press Enter to continue...")
            return
        
        try:
            # Load key and decrypt
            from key_manager import SecureKeyManager
            from visualization import plot_results
            import numpy as np
            
            key_manager = SecureKeyManager()
            key_id = secret_key_path.stem.replace("_secret.key", "")
            loaded_secret_key = key_manager.load_keys(key_id=key_id)  # ✅ Single return value
            
            temp_admin = Admin(name="Visualization", secret_key=loaded_secret_key)
            decrypted_avg = temp_admin.decrypt_average(self.encrypted_avg_result)
            
            # Extract plain grades and student names
            if self.professor.students_data is not None:
                grades = self.professor.students_data['grade'].values
                student_names = self.professor.students_data['student_name'].values
            else:
                print("  ⚠️  Original grade data not available for comparison")
                input("\n  Press Enter to continue...")
                return
            
            print(f"\n  📊 Generating visualization...")
            print(f"  ⏳ Processing {len(grades)} students...\n")
            
            # Generate plot
            plot_results(grades, decrypted_avg, student_names)
            
            print(f"\n  ✅ Visualization generated successfully!")
            print(f"  💾 Saved to: results/grade_analysis.png")
            
        except Exception as e:
            print(f"\n  ❌ Error generating visualization: {e}")
            import traceback
            traceback.print_exc()
        
        input("\n  Press Enter to continue...")
    
    def run(self):
        """Main menu loop"""
        while True:
            self.print_header()
            self.print_menu()
            
            choice = input("\n  Select option (1-9): ").strip()
            
            if choice == '1':
                self.manual_grade_entry()
            elif choice == '2':
                self.load_from_csv()
            elif choice == '3':
                self.display_encrypted_data()
            elif choice == '4':
                self.compute_statistics()
            elif choice == '5':
                self.decrypt_statistics()
            elif choice == '6':
                self.generate_visualization()
            elif choice == '7':
                self.generate_report()
            elif choice == '8':
                self.view_noise_log()
            elif choice == '9':
                self.print_header()
                print("👋 Thank you for using the Grade Management System!")
                print("="*70 + "\n")
                sys.exit(0)
            else:
                print("\n  ❌ Invalid option! Please select 1-9.")
                input("\n  Press Enter to continue...")