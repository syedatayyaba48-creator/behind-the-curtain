"""
console_pages - The pages of the DSA Test Console (screens/test_console.py).

Every page is a small class with the same four parts, so the console can
show any of them:

    title, about          its name, and a sentence about the structure
    handle_event(event)   its own buttons and text boxes
    update(seconds)       animations, if it has any
    draw(surface)         the structure, then its buttons and boxes

controls.py holds the layout they share.
"""
