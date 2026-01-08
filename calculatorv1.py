import os, sys, time, re

# Function to do Addition
def add(x , y):
    summ = x + y
    return summ

# Function to do Subtraction
def sub(x , y):
    subs = x - y
    return subs 

# Function to do Multiplication
def multi(x , y):
    mult = x * y
    return mult

# Function to do Division
def div(x , y):
    divs = x / y
    return divs

# Function to do exponent
def expo(x , y):
    expt = x ** y
    return expt


# Regex Dictionary for tokenizing
PATTERNOFTOKEN = re.compile(
    r"""
    \d+(\.\d+)? # Number -> (0-9), decimals
    |[+\-*/^]   # Operator -> (+), (-), (*), (/), (^)
    |\(         # Left Parentheses
    |\)         # Right Parentheses
    |\s+        # White space
    """,
    re.VERBOSE
) 

# Regex Dictionary for Number
NUMBEROFPATTERN = r"\d+(\.\d+)?"

# Dictionary for Precedence and Associativity
DICTIONARIES = {
    '+':  {'prec': 1, 'assoc': 'left'},
    '-':  {'prec': 1, 'assoc': 'left'},
    '*':  {'prec': 2, 'assoc': 'left'},
    '/':  {'prec': 2, 'assoc': 'left'},
    '^':  {'prec': 3, 'assoc': 'right'},
    'u+': {'prec': 4, 'assoc': 'right'},
    'u-': {'prec': 4, 'assoc': 'right'},
}

# Unary Constant
UNARY_OPS = {
    'u-': lambda a: -a,
    'u+': lambda a: a,
}

# Math Operator Dictionary
BINARY_OPS = {
    '+': add,
    '-': sub,
    '*': multi,
    '/': div,
    '^': expo,
}


# Function to get input
def getinput(prompt):
    userinput =input(prompt).strip()
    if userinput.lower() in ("exit", "quit", "q", "Exit", "EXIT"):
        return None
    return userinput

# Function to get input to do repeating of mathematical operation
def ask_repeat():
    while True:
        repeat = input("Again? (Y/N) : ").strip().lower()
        if repeat in ["y", 'n']:
            return repeat
        else :
            print("Your input is invalid, Please enter either the letter y or n. ")

#Function to clear the screen
def clear_screen():
    os.system ('cls' if os.name == 'nt' else 'clear')

# Lexical Format
def format_result(value, tol=1e-10):
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        if abs(value - round(value)) < tol:
            return int(round(value))
    return value


# Function to do Tokenizing using regex
def tkn(eq):
    tokens = []
    pos = 0

    for match in PATTERNOFTOKEN.finditer(eq):
        if match.start() !=pos:
            raise ValueError(f"Currently, we can't do this '{eq[pos:match.start()]}' operator yet.")
        
        token = match.group()
        
        if not token.isspace():
            tokens.append(token)

        pos = match.end()

    if pos != len(eq):
        raise ValueError(f"Invalid Character : '{eq[pos:]}'")

    return tokens

# Function to acknowledge unary or binary
def ackunary(un):
    result = []
    prev = None

    for unary in un:
        if unary in ('+', '-') and (prev is None or prev in '+-*/^('):
            result.append('u' + unary)
        else:
            result.append(unary)
        prev = unary
    return result


# Function to check if it a number
def is_number(token):
    return re.fullmatch(NUMBEROFPATTERN, token)

# Function to check if it in the Dictionaries
def is_operator(token):
    return token in DICTIONARIES


# Function to check if a token can start and end a value
def start(data):
    return is_number(data) or data == '(' or data in ('u-', 'u+')
def end(data):
    return is_number(data) or data == ')'

# Function to acknowledge implicit math rule
def implicit_multiplication(im):
    result = []

    for i, implicit in enumerate(im):
        if i > 0:
            prev = im[i -1]

            if end(prev) and start(implicit):
                result.append('*')
        result.append(implicit)
    return result



# Shunting yard popping logic
def popping(onstack, currentoperator):
    first = DICTIONARIES[onstack]['prec']
    second = DICTIONARIES[currentoperator]['prec']
    assoc = DICTIONARIES[currentoperator]['assoc']

    return(
        (assoc == 'left' and second <= first) or
        (assoc == 'right' and second < first)
    )


# Shunting Yard 
def shunting_yard(sy):
    output = []
    stack = []

    for token in sy:
        # Number
        if is_number(token):
            output.append(token)

        # Operator
        elif is_operator(token):
            while (
                stack
                and is_operator(stack[-1])
                and popping(stack[-1], token)
            ) :
                output.append(stack.pop())
            
            stack.append(token)

        # Left parenthesis
        elif token == '(':
            stack.append(token)

        # Right parenthesis
        elif token == ')':
            while stack and stack[-1] != '(':
                output.append(stack.pop())

            if not stack:
                raise ValueError('Mismatched parentheses')

            stack.pop()  # remove '('

        else:
            raise ValueError(f"Unknown token: {token}")

    while stack:
        data = stack.pop()
        if data in ('(',')'):
            raise ValueError('Mismatched parentheses')
        output.append(data)

    return output


# Function to calculate
def calculate(fix):
    stack = []

    for data in fix:
        if is_number(data):
            stack.append(float(data))
            continue
        
        if data in UNARY_OPS:
            if not stack:
                raise ValueError('Missing operand for {data}')
            a =  stack.pop()
            stack.append(UNARY_OPS[data](a))
            continue
        
        if data in BINARY_OPS:
            if len(stack) < 2:
                raise ValueError("Missing operand for binary operator")
            b = stack.pop()
            a = stack.pop()
            stack.append(BINARY_OPS[data](a , b))
            continue

        raise ValueError(f'Unknown value : {data} ')
    if len(stack) != 1:
        raise ValueError("Invalid expression")

    return stack[0]


# UX Loop
while True:
    clear_screen()
    print("================ Simple Calculator ================")
    print()
    print("How to use:")
    print("  • Enter a mathematical expression and press Enter")
    print("  • Example: 12 + 67 / 54 (76 * -67) ^ 3")
    print("  • Example: 54(76 * -67)(87+78)")
    print()
    print("Supported operators:")
    print("  • Addition (+)")
    print("  • Subtraction (-)")
    print("  • Multiplication (*)")
    print("  • Division (/)")
    print("  • Exponentiation (^)")
    print()
    print("Limitations:")
    print("  • No letters or variables (x, y, etc.)")
    print("  • No advanced math functions")
    print()
    print("Type 'exit' to quit the calculator")
    print("==================================================")


    userinput = getinput("Input Math Expression (or 'exit) :")

    if userinput is None:
        print("Goodbye & Thank You")
        break

    try:
        tokens  = tkn(userinput)
        tokens  = ackunary(tokens)
        tokens  = implicit_multiplication(tokens)
        postfix = shunting_yard(tokens)
        if postfix.count('^') > 3:
            raise ValueError("Exponentiantion result too large to compute")
        result  = calculate(postfix)

        print("Result : ", format_result(result))
    except Exception as e:
        print("Error : ", e)
    
    if ask_repeat() == 'n':
        clear_screen()
        print("Goodbye & Thank You")
        break

