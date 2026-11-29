def mask(text, findings, mapping, counts):
    """Replace PII with placeholders like [NRIC_1].

    mapping and counts are shared across all messages in one request,
    so the same value always gets the same placeholder.
    """
    out, last = [], 0
    reverse = {v: k for k, v in mapping.items()}
    for typ, start, end, val in findings:
        if val in reverse:
            placeholder = reverse[val]
        else:
            counts[typ] = counts.get(typ, 0) + 1
            placeholder = f"[{typ}_{counts[typ]}]"
            mapping[placeholder] = val
            reverse[val] = placeholder
        out += [text[last:start], placeholder]
        last = end
    out.append(text[last:])
    return "".join(out)


def unmask(text, mapping):
    """Put the original values back into text."""
    for placeholder, val in mapping.items():
        text = text.replace(placeholder, val)
    return text
