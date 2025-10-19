from Pyfhel import Pyfhel
import numpy as np

# Global Pyfhel instance for context and keys
HE = Pyfhel()
# Generate context with CKKS scheme (natively supports floating-point numbers)
HE.contextGen(scheme='CKKS', n=2**14, scale=2**30, qi_sizes=[60, 30, 30, 30, 60])
HE.keyGen()  # Generate public/private keys
HE.relinKeyGen()  # Generate relinearization keys for multiplication

def generate_keys():
    """
    Generates public and secret keys using Pyfhel.
    Returns: HE instance (contains both keys)
    """
    return HE

def encrypt_data(data, public_key):
    """
    Encrypts a single data value using the public key.
    data: float or int to encrypt
    public_key: Pyfhel instance (contains public key)
    Returns: encrypted value (PyCtxt ciphertext)
    """
    # CKKS scheme: encode as array and encrypt
    data_array = np.array([float(data)], dtype=np.float64)
    return HE.encryptFrac(data_array)

def decrypt_data(encrypted_data, secret_key):
    """
    Decrypts an encrypted value using the secret key.
    encrypted_data: PyCtxt ciphertext
    secret_key: Pyfhel instance (contains secret key)
    Returns: decrypted float
    """
    # CKKS scheme: decrypt and return first element
    decrypted_array = HE.decryptFrac(encrypted_data)
    return decrypted_array[0]
  
# def get_noise_budget(ciphertext):
#     """
#     Monitor remaining noise budget in ciphertext.
#     Lower values indicate more noise accumulation.
#     Returns: noise budget in bits (int) or None if unavailable
#     """
#     try:
#         # CKKS doesn't have direct noise budget like BFV/BGV
#         # We check if ciphertext is still valid
#         return HE.noise_level(ciphertext) if hasattr(HE, 'noise_level') else None
#     except Exception as e:
#         print(f"⚠️  Could not measure noise: {e}")
#         return None

def validate_ciphertext_integrity(ciphertext, operation_name="operation"):
    """
    Validate ciphertext integrity after operations.
    CKKS accumulates error with each operation.
    
    Returns: (is_valid: bool, noise_info: str)
    """
    try:
        # Test decryption to check validity
        test_decrypt = HE.decryptFrac(ciphertext)
        
        # Check if result is reasonable (not NaN or Inf)
        if np.isnan(test_decrypt).any() or np.isinf(test_decrypt).any():
            return False, f"❌ Ciphertext corrupted after {operation_name}"
        
        # Check scale (CKKS specific)
        current_scale = ciphertext.scale
        if current_scale < 2**20:  # Warning threshold
            return True, f"⚠️  Low scale ({current_scale:.2e}) after {operation_name}"
        
        return True, f"✓ Ciphertext valid after {operation_name} (scale: {current_scale:.2e})"
    
    except Exception as e:
        return False, f"❌ Validation failed: {e}"

def monitor_operation(encrypted_input, operation_name):
    """
    Decorator-style function to monitor operations on encrypted data.
    Usage: result, status = monitor_operation(ciphertext, "addition")
    """
    is_valid, message = validate_ciphertext_integrity(encrypted_input, operation_name)
    return is_valid, message