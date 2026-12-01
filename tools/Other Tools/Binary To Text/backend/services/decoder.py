def binary_to_text(binary_str: str) -> dict:
    """
    Decodes binary sequence (0s and 1s) into human readable plain text string.
    """
    if not binary_str or not binary_str.strip():
        return {'success': False, 'error': 'Please enter binary code to decode into text.'}

    try:
        clean_input = binary_str.strip().replace(',', ' ').replace('-', ' ').replace('\n', ' ')
        tokens = [t for t in clean_input.split() if t]

        # If continuous binary string without spaces
        if len(tokens) == 1 and all(c in '01' for c in tokens[0]):
            raw = tokens[0]
            tokens = [raw[i:i+8] for i in range(0, len(raw), 8)]

        chars = []
        for token in tokens:
            b_clean = ''.join(c for c in token if c in '01')
            if b_clean:
                char_code = int(b_clean, 2)
                chars.append(chr(char_code))

        output_text = ''.join(chars)
        if not output_text:
            return {'success': False, 'error': 'Invalid binary code. Please check your 0s and 1s input.'}

        return {
            'success': True,
            'output': output_text
        }
    except Exception as e:
        raise ValueError(f"Binary decoding failed: {str(e)}")
