import logging
from pathlib import Path
from encryption_utils import generate_keys
from actors import Professor, Server, Admin
from key_manager import SecureKeyManager
from cli_menu import CLIMenu

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Initialize system and run CLI menu"""
    
    # ============================================================
    # System Initialization
    # ============================================================
    print("\n" + "="*70)
    print("🔐 HOMOMORPHIC ENCRYPTION: Grade Management System")
    print("="*70)
    print("\n⚙️  Initializing system...")
    
    # Key management
    key_manager = SecureKeyManager()
    existing_keys = key_manager.list_stored_keys()
    
    if existing_keys:
        print(f"  ✓ Loading existing keys from secure storage...")
        he_instance = key_manager.load_keys(key_id="default")
    else:
        print(f"  ✓ Generating new encryption keys...")
        he_instance = generate_keys()
        key_manager.save_keys(he_instance, he_instance, key_id="default")
    
    # Initialize actors (simplified - use same instance for public/secret key)
    professor = Professor(name="", course="")
    server = Server()
    admin = Admin(name="System Admin", secret_key=he_instance)
    
    print("  ✓ System initialized successfully!\n")
    input("Press Enter to continue to main menu...")
    
    # ============================================================
    # Run Interactive CLI
    # ============================================================
    cli = CLIMenu(professor, server, admin, he_instance, he_instance)
    cli.run()


if __name__ == "__main__":
    main()