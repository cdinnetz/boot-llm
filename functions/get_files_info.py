import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:
        full_path = os.path.join(working_directory, directory)
        
        # Get absolute paths
        abs_working_dir = os.path.abspath(working_directory)
        abs_full_path = os.path.abspath(full_path)

        # Check if full_path is within working_directory
        if not abs_full_path.startswith(abs_working_dir):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(abs_full_path):
            return f'Error: "{directory}" is not a directory'
        
        # List contents
        items = os.listdir(abs_full_path)
        result = []
        
        for item in items:
            # Get full path to the item
            item_path = os.path.join(abs_full_path, item)
            
            # Get size and check if directory
            file_size = os.path.getsize(item_path)
            is_dir = os.path.isdir(item_path)
            
            # Build the string
            line = f" - {item}: file_size={file_size} bytes, is_dir={is_dir}"
            
            # Add to result
            result.append(line)
        
        return "\n".join(result)
        
    except Exception as e:
        # import traceback
        return f"Error: {str(e)}\n{traceback.format_exc()}"
    
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)