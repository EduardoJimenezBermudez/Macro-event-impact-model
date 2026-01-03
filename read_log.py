"""Read and display the main output log"""
with open('main_output.log', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()
    
print(content)
