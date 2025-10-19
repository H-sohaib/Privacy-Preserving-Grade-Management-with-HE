import pandas as pd
from encryption_utils import encrypt_data, decrypt_data
import logging

logger = logging.getLogger(__name__)

class Professor:
    """Professor who enters and encrypts student grades"""
    def __init__(self, name, course):
        self.name = name
        self.course = course
        self.students_data = None
    
    def load_grades_from_csv(self, csv_path):
        """Load student grades from CSV file"""
        try:
            self.students_data = pd.read_csv(csv_path)
            logger.info(f"[{self.name}] Loaded {len(self.students_data)} student records from {csv_path}")
            return self.students_data
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def encrypt_all_grades(self, public_key):
        """Encrypt all student grades before sending to server"""
        if self.students_data is None:
            raise ValueError("No student data loaded. Call load_grades_from_csv first.")
        
        encrypted_grades = []
        for idx, row in self.students_data.iterrows():
            grade = row['grade']
            encrypted_grade = encrypt_data(grade, public_key)
            encrypted_grades.append({
                'student_id': row['student_id'],
                'student_name': row['student_name'],
                'encrypted_grade': encrypted_grade,
                'course': row['course']
            })
            logger.info(f"[{self.name}] Encrypted grade for {row['student_name']}")
        
        return encrypted_grades
    
    def add_student_grade(self, student_id, student_name, grade, csv_path):
        """Add a new student grade to CSV"""
        new_row = pd.DataFrame([{
            'student_id': student_id,
            'student_name': student_name,
            'grade': grade,
            'course': self.course
        }])
        new_row.to_csv(csv_path, mode='a', header=False, index=False)
        logger.info(f"[{self.name}] Added grade for {student_name}: {grade}")


class Server:
    """Server that stores encrypted grades and computes on them"""
    def __init__(self):
        self.encrypted_database = []
        self.operation_log = []
    
    def receive_encrypted_grades(self, encrypted_grades):
        """Receive and store encrypted grades from professor"""
        self.encrypted_database = encrypted_grades
        logger.info(f"[Server] Stored {len(encrypted_grades)} encrypted grades in database")
    
    def compute_encrypted_average(self):
        """Compute average on encrypted grades with noise monitoring"""
        if not self.encrypted_database:
            raise ValueError("No encrypted grades in database")
        
        from encryption_utils import validate_ciphertext_integrity
        
        encrypted_grades_only = [record['encrypted_grade'] for record in self.encrypted_database]
        num_students = len(encrypted_grades_only)
        
        # Step 1: Homomorphic sum with monitoring
        logger.info(f"[Server] Starting homomorphic sum of {num_students} encrypted grades...")
        encrypted_sum = encrypted_grades_only[0]
        
        # Monitor after first grade
        is_valid, msg = validate_ciphertext_integrity(encrypted_sum, "initial")
        logger.info(f"[Server] {msg}")
        self.operation_log.append({"operation": "initial", "status": msg})
        
        # Add remaining grades
        for i, enc_grade in enumerate(encrypted_grades_only[1:], start=2):
            encrypted_sum = encrypted_sum + enc_grade
            
            # Monitor every few operations
            if i % 2 == 0 or i == num_students:
                is_valid, msg = validate_ciphertext_integrity(encrypted_sum, f"addition_{i}/{num_students}")
                logger.info(f"[Server] {msg}")
                self.operation_log.append({"operation": f"sum_{i}", "status": msg})
                
                if not is_valid:
                    logger.error(f"[Server] ❌ Ciphertext integrity compromised at step {i}")
                    raise RuntimeError(f"Computation failed: {msg}")
        
        # Step 2: Homomorphic average with monitoring
        encrypted_avg = encrypted_sum * (1.0 / num_students)
        is_valid, msg = validate_ciphertext_integrity(encrypted_avg, "final_average")
        logger.info(f"[Server] {msg}")
        self.operation_log.append({"operation": "average", "status": msg})
        
        if not is_valid:
            logger.error(f"[Server] ❌ Final average ciphertext is invalid")
            raise RuntimeError(f"Average computation failed: {msg}")
        
        logger.info(f"[Server] ✅ Encrypted average computed successfully for {num_students} students")
        return encrypted_avg
      
    def get_encrypted_grades_for_course(self, course):
        """Filter encrypted grades by course"""
        return [record for record in self.encrypted_database if record['course'] == course]

    def get_operation_log(self):
        """Return the noise monitoring log"""
        return self.operation_log

class Admin:
    """Admin/Department head who can decrypt final results"""
    def __init__(self, name, secret_key):
        self.name = name
        self.secret_key = secret_key
    
    def decrypt_average(self, encrypted_average):
        """Decrypt the final average result"""
        decrypted_avg = decrypt_data(encrypted_average, self.secret_key)
        logger.info(f"[{self.name}] Decrypted average: {decrypted_avg:.2f}")
        return decrypted_avg
    
    def generate_report(self, course, decrypted_average, num_students):
        """Generate a privacy-preserving report"""
        report = f"""
        {'='*60}
        📊 COURSE STATISTICS REPORT (PRIVACY-PRESERVING)
        {'='*60}
        Course: {course}
        Number of Students: {num_students}
        Class Average: {decrypted_average:.2f}/20
        
        Note: Individual grades remain encrypted and private.
        Only aggregate statistics are available.
        {'='*60}
        """
        logger.info(f"[{self.name}] Generated report for {course}")
        return report