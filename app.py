from flask import Flask, render_template, request
import itertools

app = Flask(__name__)

# Proposition definitions
propositions = {
    "Simple": {
        "definition": "A simple proposition contains only a single variable.",
        "example": "p"
    },
    "Compound": {
        "definition": "A compound proposition combines two variables using logical AND (∧).",
        "example": "(p ∧ q)"
    },
    "Conditional": {
        "definition": "A conditional proposition expresses implication (if p then q).",
        "example": "(p → q)"
    },
    "Biconditional": {
        "definition": "A biconditional proposition expresses equivalence (p if and only if q, or extended as p ↔ q ↔ r).",
        "example": "(p ↔ q ↔ r)"
    },
    "Negation": {
        "definition": "A negation denies the truth of a proposition.",
        "example": "¬p"
    }
}


@app.route('/')
def index():
    return render_template('index.html', topics=list(propositions.keys()))


@app.route('/topic/<name>')
def topic(name):
    if name not in propositions:
        return "Invalid Topic"
    data = propositions[name]
    return render_template('topic.html', name=name, definition=data['definition'], example=data['example'])


@app.route('/generate', methods=['POST'])
def generate():
    topic = request.form['topic']
    num_vars = int(request.form['num_vars'])
    num_vars = min(max(num_vars, 1), 3)  # Clamp between 1 and 3

    # Generate variable names p, q, r
    variables = [chr(112 + i) for i in range(num_vars)]  # p, q, r
    table = list(itertools.product([True, False], repeat=num_vars))

    # Store sub-steps and final results
    sub_columns = []
    rows = []

    for row in table:
        vals = dict(zip(variables, row))
        p = vals.get('p', False)
        q = vals.get('q', False)
        r = vals.get('r', False)

        steps = []
        result = None

        # Evaluate by topic
        if topic == "Simple":
            result = p
        elif topic == "Compound":
            result = p and q
            steps = [("p ∧ q", result)]
        elif topic == "Conditional":
            result = (not p) or q
            steps = [("p → q", result)]
        elif topic == "Biconditional":
            # Biconditional for 2 or 3 variables
            if num_vars == 2:
                step1 = p == q
                steps = [("(p ↔ q)", step1)]
                result = step1
            elif num_vars == 3:
                step1 = p == q
                step2 = step1 == r  # (p ↔ q) ↔ r
                steps = [("(p ↔ q)", step1), ("(p ↔ q ↔ r)", step2)]
                result = step2
            else:
                result = p
        elif topic == "Negation":
            result = not p
            steps = [("¬p", result)]

        rows.append({
            "inputs": row,
            "steps": steps,
            "final": result
        })

        # Collect subcolumn names
        for label, _ in steps:
            if label not in sub_columns:
                sub_columns.append(label)

    return render_template(
        'truth_table.html',
        topic=topic,
        variables=variables,
        sub_columns=sub_columns,
        rows=rows
    )


if __name__ == '__main__':
    app.run(debug=True)
