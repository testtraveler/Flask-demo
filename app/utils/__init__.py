"""老年陪伴服务系统 - 工具模块"""
from .auth import *
from .response import *
from .validation import *
from .security import *

from datetime import datetime, timezone

def mysql_timestamp()-> datetime:
    "return current timestamp in mysql format"
    return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')