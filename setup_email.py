#!/usr/bin/env python3
"""
Email configuration setup for the Multi-Agent Enterprise Support System.
This script helps you configure and test email notifications for escalation.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path
import getpass


def test_email_configuration(smtp_server, smtp_port, username, password, test_email):
    """Test email configuration by sending a test message."""
    try:
        print("🔄 Testing email configuration...")
        
        # Create test message
        msg = MIMEMultipart()
        msg['From'] = username
        msg['To'] = test_email
        msg['Subject'] = "Multi-Agent System - Email Test"
        
        body = """
        This is a test email from your Multi-Agent Enterprise Support System.
        
        If you receive this email, your escalation notifications are configured correctly!
        
        System Details:
        - SMTP Server: {smtp_server}
        - Port: {smtp_port}
        - From: {username}
        
        The system is ready to send escalation notifications to human agents.
        """.format(smtp_server=smtp_server, smtp_port=smtp_port, username=username)
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(username, password)
        server.send_message(msg)
        server.quit()
        
        print("✅ Test email sent successfully!")
        print(f"📧 Check {test_email} for the test message")
        return True
        
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        print("\n💡 Common issues:")
        print("   • Check username/password (use app passwords for Gmail)")
        print("   • Verify SMTP server and port settings")
        print("   • Ensure 'Less secure app access' is enabled (if applicable)")
        print("   • Check firewall/network restrictions")
        return False


def setup_gmail():
    """Setup Gmail configuration."""
    print("📧 Gmail Setup")
    print("-" * 20)
    print("For Gmail, you'll need to:")
    print("1. Enable 2-Factor Authentication")
    print("2. Generate an App Password")
    print("3. Use the App Password instead of your regular password")
    print()
    
    email = input("Gmail address: ").strip()
    print("\n🔑 App Password Setup:")
    print("1. Go to: https://myaccount.google.com/apppasswords")
    print("2. Generate a new app password for 'Mail'")
    print("3. Use that 16-character password below")
    
    app_password = getpass.getpass("App Password (16 characters): ").strip()
    
    return {
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587,
        "username": email,
        "password": app_password
    }


def setup_outlook():
    """Setup Outlook/Hotmail configuration."""
    print("📧 Outlook/Hotmail Setup")
    print("-" * 25)
    
    email = input("Outlook/Hotmail address: ").strip()
    password = getpass.getpass("Password: ").strip()
    
    return {
        "smtp_server": "smtp-mail.outlook.com",
        "smtp_port": 587,
        "username": email,
        "password": password
    }


def setup_custom():
    """Setup custom SMTP configuration."""
    print("📧 Custom SMTP Setup")
    print("-" * 20)
    
    smtp_server = input("SMTP Server: ").strip()
    smtp_port = int(input("SMTP Port (usually 587 or 465): ").strip())
    username = input("Username/Email: ").strip()
    password = getpass.getpass("Password: ").strip()
    
    return {
        "smtp_server": smtp_server,
        "smtp_port": smtp_port,
        "username": username,
        "password": password
    }


def update_env_file(config, escalation_email):
    """Update .env file with email configuration."""
    env_file = Path(".env")
    
    # Read existing content
    if env_file.exists():
        with open(env_file, 'r') as f:
            lines = f.readlines()
    else:
        lines = []
    
    # Remove existing email config lines
    lines = [line for line in lines if not any(
        line.startswith(key) for key in [
            'SMTP_SERVER', 'SMTP_PORT', 'EMAIL_USERNAME', 
            'EMAIL_PASSWORD', 'ESCALATION_EMAIL'
        ]
    )]
    
    # Add new email configuration
    lines.append(f"\n# Email Configuration for Escalation\n")
    lines.append(f"SMTP_SERVER={config['smtp_server']}\n")
    lines.append(f"SMTP_PORT={config['smtp_port']}\n")
    lines.append(f"EMAIL_USERNAME={config['username']}\n")
    lines.append(f"EMAIL_PASSWORD={config['password']}\n")
    lines.append(f"ESCALATION_EMAIL={escalation_email}\n")
    
    # Write updated content
    with open(env_file, 'w') as f:
        f.writelines(lines)
    
    print(f"✅ Email configuration saved to {env_file}")


def main():
    """Main email setup function."""
    print("📧 Multi-Agent System - Email Configuration Setup")
    print("=" * 55)
    
    print("\nThis will configure email notifications for critical issue escalation.")
    print("When the system detects critical issues, it will automatically email human agents.")
    print()
    
    # Choose email provider
    print("Choose your email provider:")
    print("1. Gmail")
    print("2. Outlook/Hotmail")
    print("3. Custom SMTP")
    
    choice = input("\nEnter choice (1, 2, or 3): ").strip()
    
    if choice == "1":
        config = setup_gmail()
    elif choice == "2":
        config = setup_outlook()
    elif choice == "3":
        config = setup_custom()
    else:
        print("Invalid choice. Exiting.")
        return
    
    # Get escalation email
    print(f"\n📨 Escalation Email Setup")
    print("This is where critical issue notifications will be sent.")
    escalation_email = input("Escalation email address: ").strip()
    
    # Test configuration
    print(f"\n🧪 Testing Email Configuration")
    test_email = input(f"Send test email to ({escalation_email}): ").strip() or escalation_email
    
    if test_email_configuration(
        config['smtp_server'], 
        config['smtp_port'], 
        config['username'], 
        config['password'], 
        test_email
    ):
        # Save configuration
        update_env_file(config, escalation_email)
        
        print(f"\n🎉 Email Configuration Complete!")
        print("=" * 40)
        print("✅ SMTP settings configured")
        print("✅ Test email sent successfully")
        print("✅ Configuration saved to .env file")
        
        print(f"\n🚨 Escalation System Ready!")
        print("The system will now automatically email human agents when:")
        print("   • Critical security issues are detected")
        print("   • High-priority issues can't be resolved")
        print("   • System errors require human intervention")
        
        print(f"\n📧 Notifications will be sent to: {escalation_email}")
        
    else:
        print(f"\n⚠️  Email configuration failed.")
        print("Please check your settings and try again.")
        print("You can run this script again to reconfigure email.")


if __name__ == "__main__":
    main()
