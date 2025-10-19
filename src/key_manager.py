import os
import json
from pathlib import Path
from cryptography.fernet import Fernet
import logging

logger = logging.getLogger(__name__)

class SecureKeyManager:
    """
    Manages secure storage and retrieval of encryption keys.
    Keys are encrypted at rest using Fernet (symmetric encryption).
    """
    
    def __init__(self, keys_dir="secure_keys"):
        self.keys_dir = Path(__file__).parent.parent / keys_dir
        self.keys_dir.mkdir(exist_ok=True, mode=0o700)  # Owner-only permissions
        self.master_key_file = self.keys_dir / ".master.key"
        self.master_key = self._load_or_create_master_key()
    
    def _load_or_create_master_key(self):
        """Load existing master key or generate new one"""
        if self.master_key_file.exists():
            logger.info("Loading existing master key...")
            with open(self.master_key_file, 'rb') as f:
                return f.read()
        else:
            logger.info("Generating new master key...")
            master_key = Fernet.generate_key()
            with open(self.master_key_file, 'wb') as f:
                f.write(master_key)
            # Set restrictive permissions (owner read/write only)
            os.chmod(self.master_key_file, 0o600)
            logger.info(f"✅ Master key saved to {self.master_key_file}")
            return master_key
    
    def save_keys(self, public_key_obj, secret_key_obj, key_id="default"):
        """
        Save FHE keys securely to disk.
        Keys are serialized and encrypted using master key.
        """
        fernet = Fernet(self.master_key)
        
        # Save public key
        public_path_tmp = self.keys_dir / f"{key_id}_public.tmp"
        public_path_enc = self.keys_dir / f"{key_id}_public.key.enc"
        
        public_key_obj.save_public_key(str(public_path_tmp))
        with open(public_path_tmp, 'rb') as f:
            encrypted_public = fernet.encrypt(f.read())
        
        with open(public_path_enc, 'wb') as f:
            f.write(encrypted_public)
        public_path_tmp.unlink()  # Delete temporary file
        os.chmod(public_path_enc, 0o600)
        
        # Save secret key
        secret_path_tmp = self.keys_dir / f"{key_id}_secret.tmp"
        secret_path_enc = self.keys_dir / f"{key_id}_secret.key.enc"
        
        secret_key_obj.save_secret_key(str(secret_path_tmp))
        with open(secret_path_tmp, 'rb') as f:
            encrypted_secret = fernet.encrypt(f.read())
        
        with open(secret_path_enc, 'wb') as f:
            f.write(encrypted_secret)
        secret_path_tmp.unlink()
        os.chmod(secret_path_enc, 0o600)
        
        # Save metadata
        metadata = {
            "key_id": key_id,
            "scheme": "CKKS",
            "created_at": str(Path(public_path_enc).stat().st_mtime)
        }
        metadata_path = self.keys_dir / f"{key_id}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        os.chmod(metadata_path, 0o600)
        
        logger.info(f"✅ Keys securely saved with ID: {key_id}")
        logger.info(f"   Public key: {public_path_enc.name}")
        logger.info(f"   Secret key: {secret_path_enc.name}")
        
        return {
            "public_key_path": str(public_path_enc),
            "secret_key_path": str(secret_path_enc),
            "metadata_path": str(metadata_path)
        }
    
    def load_keys(self, key_id="default"):
      """Load and decrypt FHE keys from disk."""
      from encryption_utils import HE
      
      fernet = Fernet(self.master_key)
      
      # Simplified: use context manager and reduce repetition
      for key_type in ['public', 'secret']:
          enc_path = self.keys_dir / f"{key_id}_{key_type}.key.enc"
          tmp_path = self.keys_dir / f"{key_id}_{key_type}.tmp"
          
          if not enc_path.exists():
              raise FileNotFoundError(f"{key_type.title()} key not found: {enc_path}")
          
          # Decrypt and write temp file
          with open(enc_path, 'rb') as f:
              decrypted = fernet.decrypt(f.read())
          with open(tmp_path, 'wb') as f:
              f.write(decrypted)
          
          # Load into HE instance
          if key_type == 'public':
              HE.load_public_key(str(tmp_path))
          else:
              HE.load_secret_key(str(tmp_path))
          
          tmp_path.unlink()  # Cleanup
      
      logger.info(f"✅ Keys loaded from secure storage (ID: {key_id})")
      return HE  # Return single instance, not (HE, HE)
    
    def list_stored_keys(self):
        """List all stored key IDs"""
        metadata_files = self.keys_dir.glob("*_metadata.json")
        keys = []
        for meta_file in metadata_files:
            with open(meta_file, 'r') as f:
                keys.append(json.load(f))
        return keys