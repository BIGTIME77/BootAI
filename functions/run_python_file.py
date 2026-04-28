import os
import subprocess
from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
    
        # Will be True or False
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
            
        output_string = ""
        command = ["python", target_file]
        if args != None:
            command.extend(args)
        run_command = subprocess.run(command, cwd=working_dir_abs, capture_output=True, text=True, timeout=30)
        if run_command.returncode != 0:
            output_string += f"Process exited with code {run_command.returncode}\n"
        if run_command.stdout == "" and run_command.stderr == "":
            output_string += "No output produced\n"
        if run_command.stdout != "":
            output_string += f"STDOUT:\n{run_command.stdout}"
        if run_command.stderr != "":
            output_string += f"STDERR:\n{run_command.stderr}"
        return output_string
    
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the selected python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="path to the file that is being run",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="the optional arguments being used to run the program",
                    ),
                ),
        },
    ),
)