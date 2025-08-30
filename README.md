# LibConnect 📚

LibConnect is a smart library management system built with **Django + TailwindCSS**.  
Features:
- User signup/login/logout
- Book contribution, edit & delete
- Smart AI-based recommendations
- Modern Tailwind UI

## Setup
```bash
git clone https://github.com/yourusername/LibConnect.git
cd LibConnect
python -m venv venv
source venv/bin/activate   # On macOS/Linux
venv\Scripts\activate      # On Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
