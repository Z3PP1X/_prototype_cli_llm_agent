import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description=("Write to a specified file."),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=("Path to the file to write, "
                             "relative to the working directory"),
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Text content to write to the file",
            ),
        },
        required=["file_path", "content"],
    ),
)


def write_file(working_directory, file_path, content):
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
                f'Error: Cannot read "{file_path}" as it is '
                f"outside the permitted working directory"
            )

        if os.path.isdir(target_file_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(absolute_working_directory, exist_ok=True)

        with open(target_file_path, "w") as f:
            f.write(content)
            f.close()

            return (
                f'Successfully wrote to "{file_path}" '
                f"({len(content)} characters written)"
            )

    except Exception as e:
        return f"Error: {e}"
