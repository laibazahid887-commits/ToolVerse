def text_to_binary(text: str, delimiter: str = ' ', bits: int = 8) -> dict:
    """
    Converts plain text string into 8-bit or 7-bit binary representation.
    """
    if not text:
        return {'success': False, 'error': 'Please enter text to convert into binary.'}

    try:
        binary_list = []
        for char in text:
            # Get ordinal value
            code = ord(char)
            # Format as binary with zero padding
            b_str = format(code, f'0{bits}b')
            binary_list.append(b_str)

        sep = ' '
        if delimiter == 'none':
            sep = ''
        elif delimiter == 'comma':
            sep = ', '
        elif delimiter == 'hyphen':
            sep = '-'

        result_binary = sep.join(binary_list)

        char_count = len(text)
        byte_count = len(text.encode('utf-8'))
        total_bits = char_count * bits

        raw_bits = ''.join(binary_list)
        ones_count = raw_bits.count('1')
        zeros_count = raw_bits.count('0')

        return {
            'success': True,
            'mode': 'text-to-binary',
            'output': result_binary,
            'charCount': char_count,
            'byteCount': byte_count,
            'totalBits': total_bits,
            'onesCount': ones_count,
            'zerosCount': zeros_count
        }
    except Exception as e:
        raise ValueError(f"Text to binary conversion failed: {str(e)}")


def binary_to_text(binary_str: str) -> dict:
    """
    Converts binary string back into human readable plain text.
    """
    if not binary_str:
        return {'success': False, 'error': 'Please enter binary code to convert into text.'}

    try:
        # Clean string: keep only 0s, 1s, and spaces/commas/hyphens
        clean_str = binary_str.replace(',', ' ').replace('-', ' ').replace('\n', ' ').strip()
        tokens = [t for t in clean_str.split() if t]

        # If user provided a continuous block of 0s and 1s without spaces (e.g. 0100100001100101)
        if len(tokens) == 1 and all(c in '01' for c in tokens[0]):
            raw = tokens[0]
            # Split into 8-bit chunks
            tokens = [raw[i:i+8] for i in range(0, len(raw), 8)]

        chars = []
        for token in tokens:
            # Strip non 0 and 1
            b_clean = ''.join(c for c in token if c in '01')
            if b_clean:
                char_code = int(b_clean, 2)
                chars.append(chr(char_code))

        output_text = ''.join(chars)
        char_count = len(output_text)
        byte_count = len(output_text.encode('utf-8'))

        return {
            'success': True,
            'mode': 'binary-to-text',
            'output': output_text,
            'charCount': char_count,
            'byteCount': byte_count
        }
    except Exception as e:
        raise ValueError(f"Binary to text conversion failed: {str(e)}")
