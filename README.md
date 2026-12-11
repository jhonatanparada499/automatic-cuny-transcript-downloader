# CUNY Transcript Downloader

## Quick Start
### Ubuntu/Debian
Run following assuming [keyring credentials](#Credentials-Setup) have been setup and an there is an virtual environment called "venv" with the required dependencies.  
```
$ bash run_get_transcript.sh
```

## Credentials Setup
```python
import keyring
keyring.set_password("cuny", "username", "your.name@login.cuny.edu")  
keyring.set_password("cuny", "password", "YOUR_PASSWORD")  
keyring.set_password("cuny", "totp_secret", "YOUR_BASE32_SECRET")  
```

## Environment
```
$ python3 -m venv venv
```

## Future Features
- Add docker container for app

## Testing
```
$ playwright codegen
```

## References
- https://www.w3schools.com/python/python_virtualenv.asp  
