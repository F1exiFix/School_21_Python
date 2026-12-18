import json
import sys

def error_exit(message):
    print("Error: " + message, file=sys.stderr)
    sys.exit(1)

def read_file(filename):
    try:
        f = open(filename, "r", encoding="utf-8")
        content = f.read()
        f.close()
        return content
    except FileNotFoundError:
        error_exit("file not found")


def parse_json(data):
    try:
        obj = json.loads(data)
        return obj
    except json.JSONDecodeError:
        error_exit("invalid JSON")

def validate_movie(movie):
    if type(movie) != dict:
        error_exit("movie is not an object")
    if "title" not in movie:
        error_exit("movie missing 'title' field")
    if "year" not in movie:
        error_exit("movie missing 'year' field")
    if type(movie["title"]) != str:
        error_exit("'title' must be a string")
    year = movie["year"]
    if type(year) == bool:
        error_exit("'year' cannot be boolean")
    if type(year) != int:
        error_exit("'year' must be an integer")

def validate_movie_list(movies, list_name):
    if type(movies) != list:
        error_exit(list_name + " must be an array")
    for movie in movies:
        validate_movie(movie)

def check_sorted(movies, list_name):
    for i in range(len(movies) - 1):
        current_year = movies[i]["year"]
        next_year = movies[i + 1]["year"]
        if current_year > next_year:
            error_exit(list_name + " is not sorted by year")

def validate_structure(obj):
    if type(obj) != dict:
        error_exit("root must be an object")
    
    if "list1" not in obj:
        error_exit("missing 'list1'")
    if "list2" not in obj:
        error_exit("missing 'list2'")
    
    list1 = obj["list1"]
    list2 = obj["list2"]
    
    validate_movie_list(list1, "list1")
    validate_movie_list(list2, "list2")
    
    check_sorted(list1, "list1")
    check_sorted(list2, "list2")
    
    return list1, list2

def merge_lists(list1, list2):
    result = []
    i = 0
    j = 0

    while i < len(list1) and j < len(list2):
        if list1[i]["year"] <= list2[j]["year"]:
            result.append(list1[i])
            i = i + 1
        else:
            result.append(list2[j])
            j = j + 1

    while i < len(list1):
        result.append(list1[i])
        i = i + 1
    
    while j < len(list2):
        result.append(list2[j])
        j = j + 1
    
    return result

def main():
    filename = "input.txt"
 
    content = read_file(filename)

    if content.strip() == "":
        print("Empty file")
        return

    obj = parse_json(content)

    list1, list2 = validate_structure(obj)

    merged = merge_lists(list1, list2)

    output = {"list0": merged}
    print(json.dumps(output, indent=2, ensure_ascii=False))

main()