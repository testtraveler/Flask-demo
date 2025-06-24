"""密钥生成工具（无等号版本）"""
import secrets
import argparse
import string

def generate_key(length=64):
    """生成随机密钥（不使用Base64编码）
    :param length: 密钥字符长度
    :return: 随机密钥字符串
    """
    if length < 32:
        raise ValueError("密钥长度至少32字符")
    
    # 使用字母、数字和安全符号
    chars = string.ascii_letters + string.digits + '-_'
    return ''.join(secrets.choice(chars) for _ in range(length))

def main():
    parser = argparse.ArgumentParser(description='生成安全的随机密钥（无等号）')
    parser.add_argument('--length', type=int, default=64, 
                       help='密钥长度(默认64字符)')
    parser.add_argument('--type', choices=['flask', 'jwt'], default='flask', 
                       help='密钥类型: flask或jwt(默认flask)')
    
    args = parser.parse_args()
    
    try:
        key = generate_key(args.length)
        print(f"生成的{args.type.upper()}_KEY:")
        print(key)
        
        print("\n请将以下内容添加到.env文件:")
        print(f"{args.type.upper()}_KEY={key}")
            
    except ValueError as e:
        print(f"错误: {e}")

if __name__ == '__main__':
    main()
