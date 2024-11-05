def parse_tmdl(tmdl_file=None, tdml=None):
    def get_indentation(line):
        stripped_line = line.strip()
        if not stripped_line:  # Handle empty lines
            return None
        else:
            return len(line) - len(stripped_line)

    with open(tmdl_file, "r") as file:
        lines = file.readlines()
        lines = [line for line in lines if line.strip()]
    tmdl_dict = {}
    current_level1 = None
    current_level2 = None
    i = 0

    while i < len(lines):

        line = lines[i]
        stripped_line = line.strip()

        indentation = get_indentation(line)

        if indentation == 1:
            # Level 1 - Object Declaration
            current_level1 = stripped_line
            tmdl_dict[current_level1] = {}
        elif indentation == 2:
            # Level 2 - Object Properties and Child Objects
            if stripped_line.endswith("="):
                property_lines = []
                property_lines.append(stripped_line)
                i += 1
                while i < len(lines):
                    next_line = lines[i]
                    next_stripped_line = next_line.strip()
                    if get_indentation(next_line) > indentation:
                        property_lines.append(next_stripped_line)
                    else:
                        break
                    i += 1

                combined_property = "\n".join(property_lines)
                key, value = combined_property.split("=", 1)
                tmdl_dict[current_level1][key.strip()] = value.strip()
                i -= 1  # Step back to process the next line correctly
            elif "=" in stripped_line:
                # Expression properties
                key, value = stripped_line.split("=", 1)
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    next_stripped_line = next_line.strip()
                    if next_line.strip():
                        if get_indentation(next_line) > indentation:
                            current_level2 = key.strip()
                            tmdl_dict[current_level1][current_level2] = {}
                            tmdl_dict[current_level1][current_level2][
                                "value"
                            ] = value.strip()
                        else:
                            tmdl_dict[current_level1][key.strip()] = value.strip()
                else:
                    tmdl_dict[current_level1][key.strip()] = value.strip()
            elif ":" in stripped_line:
                # Non-expression propertiesq
                key, value = stripped_line.split(":", 1)
                tmdl_dict[current_level1][key.strip()] = value.strip()
            else:
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    next_stripped_line = next_line.strip()
                    if next_line.strip():
                        if get_indentation(next_line) > indentation:
                            current_level2 = stripped_line
                            tmdl_dict[current_level1][current_level2] = {}
                        else:
                            print("unexpected behaivour")

        elif indentation == 3 and current_level2:
            # Level 3 - Child Object Properties
            if stripped_line.endswith("="):
                property_lines = []
                property_lines.append(stripped_line)
                i += 1
                while i < len(lines):
                    next_line = lines[i]
                    next_stripped_line = next_line.strip()
                    if not next_stripped_line:  # Skip empty lines
                        i += 1
                        continue
                    if next_stripped_line and get_indentation(next_line) > indentation:
                        property_lines.append(next_stripped_line)
                    else:
                        break
                    i += 1

                combined_property = "\n".join(property_lines)
                key, value = combined_property.split("=", 1)
                tmdl_dict[current_level1][current_level2][key.strip()] = value.strip()
                i -= 1  # Step back to process the next line correctly
            elif "=" in stripped_line:
                # Expression properties
                key, value = stripped_line.split("=", 1)
                tmdl_dict[current_level1][current_level2][key.strip()] = value.strip()
            elif ":" in stripped_line:
                # Non-expression properties
                key, value = stripped_line.split(":", 1)
                tmdl_dict[current_level1][current_level2][key.strip()] = value.strip()

        i += 1

    return tmdl_dict


# TODO remove
def format_tmdl(tmdl_content):
    def get_indentation_level(line):
        # Determine indentation level by counting leading tabs or spaces
        if line.startswith("\t"):
            return len(line) - len(line.lstrip("\t"))
        elif line.startswith(" "):
            return len(line) - len(line.lstrip(" "))
        else:
            return 0

    def add_indent(line, indent_level):
        return "\t" * indent_level + line.strip()

    formatted_lines = []
    current_indent_level = 0

    # Split content by lines
    lines = tmdl_content.splitlines()

    for line in lines:
        stripped_line = line.strip()

        if not stripped_line:
            # Skip empty lines
            continue

        # Identify level by TMDL keywords
        if stripped_line.startswith("table") or stripped_line.startswith("partition"):
            current_indent_level = 0
        elif stripped_line.startswith("column") or stripped_line.startswith(
            "annotation"
        ):
            current_indent_level = 1
        elif (
            stripped_line.startswith("dataType")
            or stripped_line.startswith("lineageTag")
            or stripped_line.startswith("formatString")
            or stripped_line.startswith("summarizeBy")
            or stripped_line.startswith("sourceColumn")
        ):
            current_indent_level = 2
        elif stripped_line.startswith("source") or stripped_line.startswith("let"):
            current_indent_level = 1
        elif stripped_line.startswith("#"):
            current_indent_level = 2

        # Add indentation and format the line
        formatted_line = add_indent(line, current_indent_level)
        formatted_lines.append(formatted_line)

    return "\n".join(formatted_lines)
