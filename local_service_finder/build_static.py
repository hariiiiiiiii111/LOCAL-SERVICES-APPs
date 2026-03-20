import os
import re
import shutil
from app import app
from db import get_db_connection

def replace_links(html_content):
    html = html_content.decode('utf-8')
    
    # Replace dynamic routes with static files
    html = html.replace('href="/"', 'href="index.html"')
    html = html.replace('href="/login"', 'href="login.html"')
    html = html.replace('href="/signup"', 'href="signup.html"')
    html = html.replace('href="/dashboard"', 'href="dashboard.html"')
    
    # Remove query string URLs for index.html categories by replacing href="/services?..." with href="index.html"
    html = re.sub(r'href="/services[^"]*"', 'href="index.html"', html)
    html = re.sub(r'action="/services"', 'action="index.html"', html)
    
    # Replace dynamic service detail links
    html = re.sub(r'href="/service/\d+"', 'href="javascript:alert(\'Demo mode: Backend required for service details.\');"', html)
    
    # Replace dashboard action links
    html = re.sub(r'href="/add_service"', 'href="javascript:alert(\'Demo mode: Action not available.\');"', html)
    html = re.sub(r'href="/edit_service/\d+"', 'href="javascript:alert(\'Demo mode: Action not available.\');"', html)
    html = re.sub(r'action="/delete_service/\d+"', 'action="javascript:alert(\'Demo mode: Action not available.\');"', html)
    html = re.sub(r'href="/logout"', 'href="index.html"', html)
    html = re.sub(r'href="/profile/\d+"', 'href="javascript:alert(\'Demo mode: Action not available.\');"', html)
    
    # Replace form actions to redirect
    html = re.sub(r'action="/login"[^>]*method="POST"', 'action="dashboard.html" method="GET"', html)
    html = re.sub(r'action="/signup"[^>]*method="POST"', 'action="login.html" method="GET"', html)
    html = html.replace('action="/login"', 'action="dashboard.html"')
    html = html.replace('action="/signup"', 'action="login.html"')
    
    # Replace static asset paths
    html = html.replace('href="/static/style.css"', 'href="./css/style.css"')
    html = html.replace('src="/static/images/', 'src="./images/')
    
    return html.encode('utf-8')

def build():
    base_dir = r'c:\helpers\local_service_finder'
    out_dir = os.path.join(base_dir, 'github_pages')
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(os.path.join(out_dir, 'css'), exist_ok=True)
    os.makedirs(os.path.join(out_dir, 'js'), exist_ok=True)
    os.makedirs(os.path.join(out_dir, 'images'), exist_ok=True)
    
    # Fetch first user to mock dashboard
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users LIMIT 1').fetchone()
    conn.close()
    
    with app.test_client() as client:
        # Index
        resp = client.get('/')
        with open(os.path.join(out_dir, 'index.html'), 'wb') as f:
            f.write(replace_links(resp.data))
            
        # Login
        resp = client.get('/login')
        with open(os.path.join(out_dir, 'login.html'), 'wb') as f:
            f.write(replace_links(resp.data))
            
        # Signup
        resp = client.get('/signup')
        with open(os.path.join(out_dir, 'signup.html'), 'wb') as f:
            f.write(replace_links(resp.data))
            
        # Dashboard
        if user:
            with client.session_transaction() as sess:
                sess['user_id'] = user['id']
                sess['name'] = user['name']
                sess['role'] = user['role']
            resp = client.get('/dashboard')
            if resp.status_code == 200:
                with open(os.path.join(out_dir, 'dashboard.html'), 'wb') as f:
                    f.write(replace_links(resp.data))
            else:
                print("Dashboard failed with status:", resp.status_code)
        else:
            print("No users found in database. Dashboard not rendered.")
            
    # Copy CSS
    css_src = os.path.join(base_dir, 'static', 'style.css')
    css_dst = os.path.join(out_dir, 'css', 'style.css')
    if os.path.exists(css_src):
        shutil.copy(css_src, css_dst)
        
    print("Static site built successfully in", out_dir)

if __name__ == '__main__':
    build()
