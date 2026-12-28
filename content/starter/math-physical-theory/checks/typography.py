"""Read the text fragments of each integer, including M4's isolated row headers."""


def wrapped_numbers(scope):
    """A page can fit horizontally even when digits in one value stack vertically."""
    return scope.locator("tbody th, tbody td").evaluate_all("""cells => cells.filter(cell => {
        const text = cell.querySelector("bdi") || cell;
        const range = document.createRange();
        range.selectNodeContents(text);
        return range.getClientRects().length !== 1;
    }).map(cell => cell.textContent.trim())""")
