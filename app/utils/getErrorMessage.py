def get_error_message(error_message, error_keys):
    error_message_str = str(error_message)
    for error_key in error_keys:
        if error_key in error_message_str:
            return error_keys[error_key]
    return "Something went wrong"
