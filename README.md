# Homomorphic Encryption Prototype: Privacy-Preserving Grade Management

## 🎯 Project Overview

This project demonstrates **homomorphic encryption** in an educational setting where:

- **Professors** enter student grades and encrypt them
- **Server** computes statistics on encrypted data without seeing individual grades
- **Admin** decrypts only aggregate results (averages, statistics)
- **Students' privacy** is preserved throughout the process

## 📋 Realistic Scenario

### Workflow:

1. Professor loads student grades from CSV file
2. Professor encrypts all grades using public key
3. Server receives and stores encrypted grades in database
4. Server computes encrypted average (without decryption)
5. Admin decrypts only the final average
6. Individual grades remain private and encrypted

### Key Privacy Features:

✅ Individual grades never exposed to server  
✅ Only aggregate statistics are decrypted  
✅ Realistic role-based architecture (Professor, Server, Admin)  
✅ CSV-based data storage (production-ready)

## 🗂️ Project Structure

```
homomorphic-encryption-prototype/
├── src/
│   ├── main.py              # Main application workflow
│   ├── encryption_utils.py  # Encryption/decryption utilities
│   ├── actors.py            # Professor, Server, Admin classes
│   ├── cli_menu.py          # Interactive CLI interface
│   ├── key_manager.py       # Secure key management
│   └── visualization.py     # Results visualization
├── grades.csv               # Student grades database
├── results/                 # Output directory for plots
├── secure_keys/             # Encrypted key storage
├── Dockerfile               # Docker container definition
├── docker-compose.yml       # Docker orchestration
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🚀 Setup Instructions

### Option 1: Docker (Recommended) 🐳

1. **Prerequisites:**

   ```bash
   # Install Docker and Docker Compose
   sudo apt-get update
   sudo apt-get install docker.io docker-compose
   ```

2. **Build and run:**

   ```bash
   # Make scripts executable
   chmod +x docker-run.sh docker-dev.sh

   # Build and start container
   ./docker-run.sh

   # Or use docker-compose directly
   docker-compose up --build
   ```

3. **Expected output:**
   - Container will build with all dependencies
   - Interactive CLI menu will appear
   - Results saved to `./results/`
   - Keys stored in `./secure_keys/`

### Option 2: Local Installation

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd homomorphic-encryption-prototype
   ```

2. **Create results directory:**

   ```bash
   mkdir -p results secure_keys
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   python src/main.py
   ```

## 💻 Usage

### Docker Commands:

```bash
# Start interactive session
docker-compose up

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop container
docker-compose down

# Development mode (with source code hot-reload)
./docker-dev.sh
```

### Expected Output:

- Step-by-step execution log
- Encrypted grades computation
- Decrypted average result
- Verification against plaintext
- Privacy-preserving report
- Visualization graph (saved to `results/`)

## 📊 Sample Data

The project includes `grades.csv` with Moroccan student data (0-20 scale):

```csv
student_id,student_name,grade,course
S021,Said El Yamani,14.5,Structures de Données
S022,Khadija Mouline,16.25,Structures de Données
...
```

## 🔒 Security Guarantees

- **Encryption:** CKKS homomorphic encryption scheme (Pyfhel)
- **Key Management:** Keys encrypted at rest with Fernet
- **Privacy:** Individual grades encrypted before server storage
- **Computation:** All statistics computed on encrypted data

## 📦 Dependencies

- **Pyfhel:** Homomorphic encryption library
- **NumPy:** Numerical computations
- **Matplotlib:** Data visualization
- **Pandas:** CSV data handling
- **Cryptography:** Secure key storage

## 🐳 Docker Architecture

```
┌─────────────────────────────────────┐
│   Docker Container                  │
│   ┌─────────────────────────────┐  │
│   │   Python 3.11 Runtime       │  │
│   │   + Pyfhel + Dependencies   │  │
│   └─────────────────────────────┘  │
│                                     │
│   Mounted Volumes:                  │
│   📁 ./results    → /app/results    │
│   📁 ./secure_keys → /app/secure_keys│
│   📄 ./grades.csv  → /app/grades.csv │
└─────────────────────────────────────┘
```

## 🎓 Educational Objectives

1. Demonstrate homomorphic encryption in real-world scenario
2. Show privacy-preserving computation on encrypted data
3. Illustrate role-based security architecture
4. Provide production-ready code patterns
5. Showcase Docker containerization

## 🔧 Development

### Running Tests:

```bash
docker-compose run --rm homomorphic-encryption pytest
```

### Debugging:

```bash
# Enter container shell
docker-compose run --rm homomorphic-encryption bash

# Run Python interactively
docker-compose run --rm homomorphic-encryption python
```

## 📝 License

MIT License - see LICENSE file for details
