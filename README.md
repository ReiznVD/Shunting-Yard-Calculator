# Project : 2 | A Simple command-line calculator built in Python.

<p align="justify">

A command-line calculator written in Python that is capable of performing basic arithmetic operations, such as addition, subtraction, multiplication, division, and exponentiation, with a focus on human-like input to allow more variance of math expressions within mathematical rules.

The aim of this project is to enhance my coding skills and improve my English proficiency. It is also a way for me to practise creating documentation. This project explores the application of tokenisation using regular expressions (regex) and the shunting yard algorithm.  

## Features 
- Supports Addition, Subtraction, Multiplication, Division, and Exponentiation
- Supports Handling Simple Invalid Input 
- Allows repeating operation without restarting
- Simple text-based menu interface
- Accept Human like based input
- Utilizing algorithm to handle math rule
  
## Requirements
- Python 3.11
- No external libraries

---

## How It Works
To understand all the steps in this section, we can look back on the previous [project](https://github.com/ReiznVD/Simple-Command-Line-Calculator). On a previous project, a user could choose from a menu to do a math operation, then insert the number to be calculated. Choosing an operator before inserting the desired number would restrict a math expression and make the calculator inflexible. Only two numbers can be calculated for each operator. 


Thus, this new project will attempt to discard the need to choose a math operation before inserting a number to give more freedom for users to use any math operation they like. To do that, this project will use the Shunting Yard algorithm to allow the math rule to be applicable. To give an example for this rule, multiplication takes precedence before addition, as with parentheses taking precedence before multiplication. In order for the shunting yard to work, the math expression given by the user must be transformed into each individual number and operator, and as a result, tokenisation is needed. 

### Step 1 - Apply tokenization to user input.
Tokenisation is a process in which a value within a constraint is separated into each individual letter or part by using a given dictionary. One such dictionary is called a regular expression, or regex. Regex was used because it offers a simpler implementation and works well for basic math expressions. In more detail about tokenisation using regex, a user would insert a math expression consisting of numerous different numbers and operators. Then, under specified regex dictionaries, those math expressions will be split into individual parts, and any token that has a different value from the regex dictionaries would result in an error, and so there is a need for error handling.
```python
import re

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

```
As from the code above, this step is separated into two parts. The foremost part is to define the regex dictionaries. On its body, five things are specified: first, match any digit equivalent to zero to nine, one or more digits, and any decimals. Second, match any operator, which is addition, subtraction, multiplication, division, and exponent. Third, match any left parentheses. Fourth, match any right parentheses. Fifth, match any whitespace. 

Under these dictionaries' rule, begin the next part, which is to do tokenisation. This part works by matching given input with the dictionary, and if it finds no match, it raises an error. If there is a whitespace, take the whitespace out to ensure that there will be no whitespace in the final result.

### Step 2 - Handle Unary operator and implicit math rule
To ensure that the user can use the calculator and treat math as a language rather than merely a simple sequence of numbers, more rules were needed to handle the diversity of being a language. Thus, this step happens to help that. In detail, in maths, the symbols of (+) and (-) outside of being used for addition and subtraction, respectively, can also be used to describe the weight of a given number, like whether such a number is negative or positive. This double application, on a simpler calculator, would break it because those calculators wouldn't be able to handle the difference. 

Another implicit rule also needs to be addressed, for example, an implicit rule of multiplication. One of them was to handle how multiplication between a number and parentheses or between parentheses and another parentheses works. Being a language, this particular problem in maths stems from how it was written. As with our understanding that "67(78+45)" means that 67 will be multiplied by the result of the addition of 78 and 45 inside parentheses. Unfortunately, tokenisation or shunting yard wasn't capable of doing that; thus, the need for this step. result.
```python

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

```
The first part of the code above shows the logic to acknowledge whether a number has a weight or not; it works by detecting the symbol 'positive' or 'negative' in a location with other operator symbols. Technically, if there are two symbols consecutively, it means the nearest symbol to the next number must be a negative or positive weight, and add the word 'u' to said symbol.

And the second part of the code above shows the logic to acknowledge an implicit multiplication rule. The code works by taking the expected tokens, scanning by the index and, through the 'start' and 'end' functions stated, if the previous token ends a value and the current token starts a value, then multiplication is implied.

### Step 3 - Apply Shunting Yard Algorithm

```python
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

# Shunting yard popping logic
def popping(onstack, currentoperator):
    first = DICTIONARIES[onstack]['prec']
    second = DICTIONARIES[currentoperator]['prec']
    assoc = DICTIONARIES[currentoperator]['assoc']

    return(
        (assoc == 'left' and second <= first) or
        (assoc == 'right' and second < first)
    )

# Function to check if it a number
def is_number(token):
    return re.fullmatch(NUMBEROFPATTERN, token)

# Function to check if it in the Dictionaries
def is_operator(token):
    return token in DICTIONARIES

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

```
Essentially, the logic above works to change the human-readable math expression (3 + 4 * 5 - 2) into a reverse Polish notation ( 3 4 5  + 2 - ), mimicking that of a railroad shunting yard. This logic works like these while respecting the operator precedence and association that had been stated in the given dictionaries. The result then can be calculated by taking the operator symbol and matching it with the equivalent operator function. 
```python
math = 3 + 4 * 5 - 2      |      output = []                    |      stack = []

math = + 4 * 5 - 2        |      output = [3]                   |      stack = []

math = 4 * 5 - 2          |      output = [3]                   |      stack = [+]

math = * 5 - 2            |      output = [3 4]                 |      stack = [+]

math = 5 - 2              |      output = [3 4]                 |      stack = [+ *]

math = - 2                |      output = [3 4 5]               |      stack = [+ *]

math = 2                  |      output = [3 4 5 * +]           |      stack = [-]

math =                    |      output = [3 4 5 * + 2]         |      stack = [-]

math =                    |      output = [3 4 5 * + 2 -]       |      stack = []
```



## License
This project is licensed under the MIT License - see the [View the License](https://github.com/ReiznVD/Shunting-Yard-Calculator/blob/main/LICENSE) file for details

## Author
Created by [ReiznVD](https://github.com/ReiznVD)
