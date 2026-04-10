import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description=("Run a python file"),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Directory path to list files from, relative to"
                    " the working directory (default is the working"
                    " directory itself)"
                ),
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Args to call the python file with.",
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=None):
    try:
        absolute_working_directory = os.path.abspath(working_directory)

        target_file_path = os.path.normpath(
            os.path.join(absolute_working_directory, file_path)
        )

        validate_target_file = (
            os.path.commonpath([absolute_working_directory, target_file_path])
            == absolute_working_directory
        )

        if not validate_target_file:
            return (
                f'Error: Cannot execute "{file_path}" as it is '
                f"outside the permitted working directory"
            )

        if not os.path.isfile(target_file_path):
            return (f'Error: "{file_path}" does not '
                    'exist or is not a regular file')

        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python3", target_file_path]

        result = subprocess.run(
            command,
            text=True,
            timeout=30,
            capture_output=True,
            cwd=absolute_working_directory,
        )

        output_list = []

        if result.check_returncode() != 0:
            error_code = result.check_returncode()
            output_list.append(f"Process exited with code {error_code}")

        if not result.stdout and not result.stderr:
            output_list.append("No output produced")
        else:
            if result.stdout:
                output_list.append(f"STDOUT: {result.stdout}")
            if result.stderr:
                output_list.append(f"STDERR: {result.stderr}")

        return " ".join(output_list)

    except Exception as e:
        return f"Error: {e}"
