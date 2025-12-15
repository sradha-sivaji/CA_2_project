from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    # This turns the Input Key (5) into a String ("5") 
    # so it matches the Cart dictionary key ("5")
    return dictionary.get(str(key))