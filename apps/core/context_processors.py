def pending_download(request):
    session = getattr(request, 'session', None)
    url = session.pop('pending_download', None) if session is not None else None
    return {'pending_download': url if isinstance(url, str) and url.startswith('/') else None}
