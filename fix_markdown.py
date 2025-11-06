import re

# Read the file
with open('handlers/user_commands.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace parse_mode
content = content.replace('parse_mode="Markdown"', 'parse_mode="HTML"')

# Replace ** with <b>
content = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', content)

# Replace ` with <code>
content = re.sub(r'`([^`]+)`', r'<code>\1</code>', content)

# Write back
with open('handlers/user_commands.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed user_commands.py")

# Fix challenges.py
with open('handlers/challenges.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('parse_mode="Markdown"', 'parse_mode="HTML"')
content = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', content)
content = re.sub(r'`([^`]+)`', r'<code>\1</code>', content)

with open('handlers/challenges.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed challenges.py")

# Fix admin_commands.py
with open('handlers/admin_commands.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('parse_mode="Markdown"', 'parse_mode="HTML"')
content = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', content)
content = re.sub(r'`([^`]+)`', r'<code>\1</code>', content)

with open('handlers/admin_commands.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed admin_commands.py")

# Fix scheduler.py
with open('scheduler.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('parse_mode="Markdown"', 'parse_mode="HTML"')
content = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', content)
content = re.sub(r'`([^`]+)`', r'<code>\1</code>', content)

with open('scheduler.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed scheduler.py")

print("\nAll files fixed! Restart the bot.")
