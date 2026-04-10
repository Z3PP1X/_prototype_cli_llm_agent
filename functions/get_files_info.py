import os
from pathlib import Path
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description=(
        "Lists files in a specified directory relative to the working"
        "directory, providing file size and directory status"
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description=("Directory path to list files from, relative to"
                             " the working directory (default is the working"
                             " directory itself)"),
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    absolute_working_directory = os.path.abspath(working_directory)

    target_dir_path = os.path.normpath(
        os.path.join(absolute_working_directory, directory)
    )

    validate_target_dir = (
        os.path.commonpath([absolute_working_directory, target_dir_path])
        == absolute_working_directory
    )

    if not validate_target_dir:
        return (
            f'Error: Cannot list "{directory}" as it is '
            f"outside the permitted working directory"
        )

    if not os.path.isdir(target_dir_path):
        return f'Error: "{directory}" is not a directory'

    res = []
    for item in Path(target_dir_path).iterdir():
        name = os.path.basename(item)
        file_size = os.path.getsize(item)
        is_dir = os.path.isdir(item)
        res.append(f"- {name}: file_size={file_size}, is_dir={is_dir} \n")
        x = ""

    return x.join(res)
