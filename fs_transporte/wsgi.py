"""Encaminha o caminho WSGI legado para a aplicação Django atual."""

from config.wsgi import application

__all__ = ["application"]
