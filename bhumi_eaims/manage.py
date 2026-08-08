#!/usr/bin/env python
"""BHUMI EAIMS - Django Management Utility.

Bhumi Enterprise Asset & Inventory Management System
Company : BHUMI ENTECH EQUIPMENTS PVT. LTD.
Made By : Rudraksha Sharma  |  +91 7302609709  |  rudraksha.aiml@gmail.com
"""
import os
import sys


def main() -> None:
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Make sure it's installed and available on your "
            "PYTHONPATH. Did you forget to activate the virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
