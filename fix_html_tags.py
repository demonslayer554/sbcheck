import re

def fix_code_tags(content):
    """Fix <code> tags that contain angle brackets"""
    # Replace <code>/command <arg></code> patterns
    # Pattern: <code>/command <something></code>
    content = re.sub(r'<code>(/[a-z_]+) <([^>]+)></code>', r'/\1 &lt;\2&gt;', content)
    
    # Remove remaining <code> tags around commands
    content = re.sub(r'<code>(/[a-z_]+)</code>', r'/\1', content)
    
    # Fix standalone <code>ID</code> or similar
    content = re.sub(r'<code>([A-Z]+)</code>', r'<code>\1</code>', content)
    
    return content

# Fix user_commands.py
print("Fixing user_commands.py...")
with open('handlers/user_commands.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = fix_code_tags(content)

with open('handlers/user_commands.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("  Done!")

# Fix challenges.py
print("Fixing challenges.py...")
with open('handlers/challenges.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = fix_code_tags(content)

with open('handlers/challenges.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("  Done!")

# Fix admin_commands.py
print("Fixing admin_commands.py...")
with open('handlers/admin_commands.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = fix_code_tags(content)

with open('handlers/admin_commands.py', 'w', encoding='utf-8') as f:
    f.write(content)
print("  Done!")

print("\nAll HTML tag issues fixed!")
