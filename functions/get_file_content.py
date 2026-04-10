import os
import config
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=(
        "Read file contents"
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description=("File path of the file to work on. "
                             " Relative to the working directory, "
                             "which is set separately."),
            ),
        },
        required=["file_path"],
    ),
)


def get_file_content(working_directory, file_path):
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

        if not os.path.isfile(target_file_path):
            return (
                'Error: File not found or is '
                f'not a regular file: "{file_path}"')

        with open(target_file_path, "r") as f:
            file_content_string = f.read(config.MAX_CHARS)

            if f.read(1):
                file_content_string += f'[... File "{file_path}" truncated '
                f"at {config.MAX_CHARS} characters]"

            return file_content_string

    except Exception as e:
        return e.message, e.args
