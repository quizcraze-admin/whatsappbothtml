# WhatsApp Bot Dashboard

A comprehensive WhatsApp automation platform with real-time messaging, AI processing, and campaign management capabilities.

## 🚀 Features

### 📱 WhatsApp Integration
- **Real-time Messaging**: Live message processing and display
- **Multi-Session Support**: Manage multiple WhatsApp sessions simultaneously
- **Webhook Integration**: Automatic message forwarding from WhatsApp API
- **Message Management**: Send, receive, and manage messages with full CRUD operations

### 🤖 AI & Automation
- **Sentiment Analysis**: Automatic message sentiment detection
- **Intent Recognition**: AI-powered message intent classification
- **Priority Detection**: Smart message prioritization system
- **Auto-Reply System**: Intelligent automated responses
- **AI Processing**: Real-time message analysis and processing

### 📊 Dashboard & Analytics
- **Real-time Dashboard**: Live connection status and statistics
- **Message Analytics**: Comprehensive message tracking and analytics
- **Campaign Management**: Create and manage messaging campaigns
- **Profile Management**: Multi-profile WhatsApp session management
- **Template System**: Pre-built message templates and categories

### 🔧 Technical Features
- **Modular Architecture**: Clean, scalable codebase with separation of concerns
- **API-First Design**: RESTful API endpoints for all operations
- **Socket.IO Integration**: Real-time updates and notifications
- **Error Handling**: Graceful error handling with demo mode fallback
- **Responsive UI**: Modern, mobile-friendly interface

## 📋 Requirements

- **Python 3.11+**
- **Node.js 18+**
- **Chrome/Chromium browser**
- **Flask & Flask-SocketIO**
- **WhatsApp Web API**

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone https://github.com/macnein1/whatsappbot.git
cd whatsappbot
```

### 2. Install Python Dependencies
```bash
# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Install Node.js Dependencies
```bash
cd whatsapp-api
npm install
cd ..
```

## 🎯 Quick Start

### 1. Start the Dashboard
```bash
python main.py
```
Dashboard will be available at: `http://localhost:5001`

### 2. Start WhatsApp API Server
```bash
cd whatsapp-api
BASE_WEBHOOK_URL=http://localhost:3000/webhook/proxy API_KEY= npm start
```
WhatsApp API will be available at: `http://localhost:3000`

**Important**: The WhatsApp API must be started with the specific webhook URL to enable real-time message forwarding to the dashboard.

### 3. Access the Dashboard
Open your browser and navigate to `http://localhost:5001`

## 📁 Project Structure

```
whatsappbot/
├── main.py                           # Main Flask application
├── api/                              # API routes and blueprints
│   ├── connection_routes.py          # Connection status endpoints
│   └── routes/                       # Feature-specific route modules
│       ├── templates_routes.py       # Message templates API
│       ├── campaigns_routes.py       # Campaign management API
│       ├── profiles_routes.py        # Profile management API
│       ├── numbers_routes.py         # Phone number management API
│       ├── analytics_routes.py       # Analytics and statistics API
│       ├── system_routes.py          # System configuration API
│       └── system/                   # Modular system routes
│           ├── notifications.py      # Notifications & activity
│           ├── info.py              # System info & metrics
│           ├── settings.py          # Settings management
│           ├── backup.py            # Backup operations
│           └── logs.py              # Log management
├── services/                         # Business logic layer
│   ├── campaign_executor.py         # Campaign execution logic
│   ├── whatsapp_sender.py          # WhatsApp API communication
│   ├── simulation_sender.py        # Fallback simulation
│   ├── profiles_service.py         # Profile management
│   ├── whatsapp_service.py         # WhatsApp session management
│   ├── settings_service.py         # Settings management
│   ├── log_service.py              # Log management
│   ├── backup_service.py           # Backup operations
│   ├── numbers_service.py          # Number management
│   └── categories_service.py       # Category management
├── utils/                           # Utility functions
│   ├── http_utils.py               # HTTP client with retry
│   ├── qr_utils.py                 # QR code generation
│   ├── file_utils.py               # File operations
│   ├── time_utils.py               # Time utilities
│   ├── system_status.py            # System status utilities
│   ├── phone_validation.py         # Phone number validation
│   ├── excel_parser.py             # Excel/CSV parsing
│   └── message_builder.py          # Message content generation
├── models/                          # Data models
│   └── data_store.py               # Mock data storage
├── config/                          # Configuration
│   └── settings.py                 # Application settings
└── templates/                       # HTML templates
```

## 🔄 Modular Architecture Overview

The project has been refactored into a clean, modular architecture following the separation of concerns principle. Here's an overview of the major refactoring efforts:

### 1. **Profiles Module Refactoring** (1171 → 300 lines, 74% reduction)
- **Services**: `profiles_service.py`, `whatsapp_service.py`, `settings_service.py`, `log_service.py`, `backup_service.py`
- **Utils**: `http_utils.py`, `qr_utils.py`, `file_utils.py`, `time_utils.py`
- **Benefits**: Clean separation of concerns, better testability, reusable components

### 2. **System Routes Refactoring** (717 → 342 lines, 52% reduction)
- **Modular Routes**: `notifications.py`, `info.py`, `settings.py`, `backup.py`, `logs.py`
- **Utils**: `system_status.py` for WhatsApp API access and system metrics
- **Benefits**: Organized by functionality, easier maintenance, better error handling

### 3. **Numbers Module Refactoring** (660 → 176 lines, 73% reduction)
- **Services**: `numbers_service.py`, `categories_service.py`
- **Utils**: `phone_validation.py`, `excel_parser.py`
- **Benefits**: Clean phone validation, file processing, better error handling

### 4. **Campaigns Module Refactoring**
- **Services**: `campaign_executor.py`, `whatsapp_sender.py`, `simulation_sender.py`
- **Utils**: `message_builder.py`
- **Benefits**: Separated business logic, better thread management, reusable components

## 🏗️ Architecture Patterns

### Service Layer Pattern
```python
# Example: Profiles Service
class ProfilesService:
    def __init__(self):
        self.whatsapp_service = WhatsAppService()
        self.settings_service = SettingsService()
    
    def get_all_profiles(self) -> List[Dict]:
        # Business logic here
        # Calls other services as needed
```

### Utility Class Pattern
```python
# Example: System Status Utils
class SystemStatusUtils:
    def check_whatsapp_api_availability(self) -> bool
    def get_connected_sessions_count(self) -> Tuple[int, int]
    def calculate_uptime(self, connection_times: List[str]) -> str
```

### Modular Blueprint Pattern
```python
# Example: System Routes
info_bp = Blueprint('info', __name__, url_prefix='/api')

@info_bp.route('/system/info', methods=['GET'])
def get_system_info():
    system_info = system_status_utils.get_system_info()
    return jsonify(system_info)
```

## 📊 Performance Improvements

### 1. **Memory Management**
- ✅ Session cleanup automated
- ✅ Inactive session termination
- ✅ Proper resource cleanup

### 2. **Error Recovery**
- ✅ Graceful degradation when WhatsApp API unavailable
- ✅ Retry mechanism for transient failures
- ✅ Fallback to cached data

### 3. **Configuration Management**
- ✅ Centralized config in `config/settings.py`
- ✅ Environment-based configuration
- ✅ Default values with override capability

## 🧪 Testing Strategy

Each module can now be tested independently:

```python
# Test profiles service
def test_profiles_service():
    service = ProfilesService()
    # Test methods...

# Test system status utils
def test_system_status():
    utils = SystemStatusUtils()
    # Test methods...

# Test phone validation
def test_phone_validation():
    from utils.phone_validation import is_valid_phone_number
    # Test validation...
```

## 🚀 Future Enhancements

### 1. **Database Integration**
- SQLAlchemy models in `models/` directory
- Repository pattern implementation

### 2. **Caching Layer**
- Redis integration for session caching
- Response caching for frequently accessed data

### 3. **Async Support**
- Async/await pattern for I/O operations
- Background task processing

### 4. **Monitoring & Logging**
- Structured logging with correlation IDs
- Performance metrics collection
- Health check endpoints

## 📝 Migration Notes

### Backward Compatibility
- ✅ All existing API endpoints work the same way
- ✅ All response formats preserved
- ✅ No frontend code changes required

### Breaking Changes
- ❌ None - All existing functionality preserved

## 🎉 Key Benefits

- **Code Reduction**: 74% reduction in main route files
- **Modularity**: 15+ separate service and utility modules
- **Testability**: Each module can be tested independently
- **Maintainability**: New features can be easily added
- **Performance**: Optimized API calls with retry mechanisms

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Follow the modular architecture patterns
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Note**: This project has been extensively refactored to follow clean architecture principles, making it more maintainable, testable, and scalable. The modular structure allows for easy extension and modification while preserving all existing functionality. 