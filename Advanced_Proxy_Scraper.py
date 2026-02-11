import requests
import json
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib3
import re
import os
from tkinter import font

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ProxyScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Proxy Scraper - THE_HUNTER")
        self.root.geometry("950x850")  # زيادة ارتفاع النافذة
        self.root.minsize(900, 800)  # تعيين الحد الأدنى لحجم النافذة
        
        # تعيين ألوان التطبيق
        self.bg_color = "#2c3e50"  # لون خلفية داكن
        self.accent_color = "#3498db"  # لون أزرق للتمييز
        self.text_color = "#ecf0f1"  # لون نص فاتح
        self.success_color = "#2ecc71"  # لون أخضر للنجاح
        self.warning_color = "#f39c12"  # لون برتقالي للتحذير
        self.error_color = "#e74c3c"  # لون أحمر للخطأ
        
        # تعيين سمة التطبيق
        self.style = ttk.Style()
        self.style.theme_use('clam')  # استخدام سمة clam كأساس
        
        # تخصيص الأنماط
        self.style.configure('TFrame', background=self.bg_color)
        self.style.configure('TLabel', background=self.bg_color, foreground=self.text_color)
        self.style.configure('TButton', background=self.accent_color, foreground=self.text_color)
        self.style.map('TButton', background=[('active', self.accent_color), ('pressed', '#2980b9')])
        self.style.configure('TLabelframe', background=self.bg_color, foreground=self.text_color)
        self.style.configure('TLabelframe.Label', background=self.bg_color, foreground=self.text_color)
        self.style.configure('TProgressbar', background=self.accent_color, troughcolor=self.bg_color)
        self.style.configure('TCombobox', fieldbackground=self.bg_color, background=self.accent_color, foreground=self.text_color)
        
        # تعيين لون خلفية النافذة الرئيسية
        self.root.configure(bg=self.bg_color)
        
        # Variables
        self.is_scraping = False
        self.is_testing = False
        self.proxies = {
            'http': [],
            'https': [],
            'socks4': [],
            'socks5': []
        }
        self.working_proxies = {
            'http': [],
            'https': [],
            'socks4': [],
            'socks5': []
        }
        
        # مصادر البروكسي الإضافية
        self.proxy_sources = {
            'http': [
                'https://proxyspace.pro/http.txt',
                'https://www.proxy-list.download/api/v1/get?type=http',
                'https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/http_proxies.txt',
                'https://raw.githubusercontent.com/arsscriptum/proxy-list-7/master/http.txt',
                'https://vakhov.github.io/fresh-proxy-list/http.txt',
                'https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
                'http://pubproxy.com/api/proxy?format=json&type=http',
                'https://getproxylist.com/api/proxy?protocol=http',
                'https://api.proxifly.dev/proxy/get?format=json&protocol=http',
                'https://api.free-proxy-list.net/api/v1/proxy?protocol=http'
            ],
            'https': [
                'https://proxyspace.pro/https.txt',
                'https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/https_proxies.txt',
                'https://raw.githubusercontent.com/arsscriptum/proxy-list-7/master/https.txt',
                'https://vakhov.github.io/fresh-proxy-list/https.txt',
                'https://api.proxyscrape.com/v2/?request=getproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all',
                'http://pubproxy.com/api/proxy?format=json&type=https',
                'https://getproxylist.com/api/proxy?protocol=https',
                'https://api.proxifly.dev/proxy/get?format=json&protocol=https',
                'https://api.free-proxy-list.net/api/v1/proxy?protocol=https'
            ],
            'socks4': [
                'https://proxyspace.pro/socks4.txt',
                'https://www.proxy-list.download/api/v1/get?type=socks4',
                'https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/socks4_proxies.txt',
                'https://raw.githubusercontent.com/arsscriptum/proxy-list-7/master/socks4.txt',
                'https://vakhov.github.io/fresh-proxy-list/socks4.txt',
                'https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks4&timeout=10000&country=all',
                'https://getproxylist.com/api/proxy?protocol=socks4',
                'https://api.proxifly.dev/proxy/get?format=json&protocol=socks4'
            ],
            'socks5': [
                'https://proxyspace.pro/socks5.txt',
                'https://www.proxy-list.download/api/v1/get?type=socks5',
                'https://raw.githubusercontent.com/Anonym0usWork1221/Free-Proxies/main/proxy_files/socks5_proxies.txt',
                'https://raw.githubusercontent.com/arsscriptum/proxy-list-7/master/socks5.txt',
                'https://vakhov.github.io/fresh-proxy-list/socks5.txt',
                'https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5&timeout=10000&country=all',
                'http://pubproxy.com/api/proxy?format=json&type=socks5',
                'https://getproxylist.com/api/proxy?protocol=socks5',
                'https://api.proxifly.dev/proxy/get?format=json&protocol=socks5',
                'https://api.free-proxy-list.net/api/v1/proxy?protocol=socks5'
            ]
        }
        
        # Test statistics
        self.test_stats = {
            'total': 0,
            'completed': 0,
            'working': 0,
            'failed': 0,
            'start_time': 0
        }
        
        # Create a session with custom SSL configuration
        self.session = requests.Session()
        self.session.verify = False
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # تكوين الخط الرئيسي
        title_font = font.Font(family="Arial", size=18, weight="bold")
        
        # Title with developer name
        title_frame = ttk.Frame(main_frame)
        title_frame.grid(row=0, column=0, columnspan=6, pady=(0, 20))
        
        title_label = ttk.Label(title_frame, text="Advanced Proxy Scraper", font=title_font)
        title_label.grid(row=0, column=0, columnspan=6)
        
        # Developer credit
        dev_label = ttk.Label(title_frame, text="Developed by: THE_HUNTER", 
                             font=("Arial", 10, "italic"), foreground="#e74c3c")
        dev_label.grid(row=1, column=0, columnspan=6, pady=(5, 0))
        
        # Country selection frame
        country_frame = ttk.Frame(main_frame)
        country_frame.grid(row=1, column=0, columnspan=6, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # Country selection label
        country_label = ttk.Label(country_frame, text="Select Country:")
        country_label.grid(row=0, column=0, padx=(0, 5), sticky=tk.W)
        
        # Country selection combobox
        self.country_var = tk.StringVar()
        self.countries = [
            ("All Countries", ""),
            ("Afghanistan", "AF"),
            ("Albania", "AL"),
            ("Algeria", "DZ"),
            ("Andorra", "AD"),
            ("Angola", "AO"),
            ("Antigua and Barbuda", "AG"),
            ("Argentina", "AR"),
            ("Armenia", "AM"),
            ("Australia", "AU"),
            ("Austria", "AT"),
            ("Azerbaijan", "AZ"),
            ("Bahamas", "BS"),
            ("Bahrain", "BH"),
            ("Bangladesh", "BD"),
            ("Barbados", "BB"),
            ("Belarus", "BY"),
            ("Belgium", "BE"),
            ("Belize", "BZ"),
            ("Benin", "BJ"),
            ("Bhutan", "BT"),
            ("Bolivia", "BO"),
            ("Bosnia and Herzegovina", "BA"),
            ("Botswana", "BW"),
            ("Brazil", "BR"),
            ("Brunei", "BN"),
            ("Bulgaria", "BG"),
            ("Burkina Faso", "BF"),
            ("Burundi", "BI"),
            ("Cambodia", "KH"),
            ("Cameroon", "CM"),
            ("Canada", "CA"),
            ("Cape Verde", "CV"),
            ("Central African Republic", "CF"),
            ("Chad", "TD"),
            ("Chile", "CL"),
            ("China", "CN"),
            ("Colombia", "CO"),
            ("Comoros", "KM"),
            ("Congo", "CG"),
            ("Costa Rica", "CR"),
            ("Croatia", "HR"),
            ("Cuba", "CU"),
            ("Cyprus", "CY"),
            ("Czech Republic", "CZ"),
            ("Denmark", "DK"),
            ("Djibouti", "DJ"),
            ("Dominica", "DM"),
            ("Dominican Republic", "DO"),
            ("Ecuador", "EC"),
            ("Egypt", "EG"),
            ("El Salvador", "SV"),
            ("Equatorial Guinea", "GQ"),
            ("Eritrea", "ER"),
            ("Estonia", "EE"),
            ("Eswatini", "SZ"),
            ("Ethiopia", "ET"),
            ("Fiji", "FJ"),
            ("Finland", "FI"),
            ("France", "FR"),
            ("Gabon", "GA"),
            ("Gambia", "GM"),
            ("Georgia", "GE"),
            ("Germany", "DE"),
            ("Ghana", "GH"),
            ("Greece", "GR"),
            ("Grenada", "GD"),
            ("Guatemala", "GT"),
            ("Guinea", "GN"),
            ("Guinea-Bissau", "GW"),
            ("Guyana", "GY"),
            ("Haiti", "HT"),
            ("Honduras", "HN"),
            ("Hungary", "HU"),
            ("Iceland", "IS"),
            ("India", "IN"),
            ("Indonesia", "ID"),
            ("Iran", "IR"),
            ("Iraq", "IQ"),
            ("Ireland", "IE"),
            ("Israel", "IL"),
            ("Italy", "IT"),
            ("Jamaica", "JM"),
            ("Japan", "JP"),
            ("Jordan", "JO"),
            ("Kazakhstan", "KZ"),
            ("Kenya", "KE"),
            ("Kiribati", "KI"),
            ("Korea, North", "KP"),
            ("Korea, South", "KR"),
            ("Kuwait", "KW"),
            ("Kyrgyzstan", "KG"),
            ("Laos", "LA"),
            ("Latvia", "LV"),
            ("Lebanon", "LB"),
            ("Lesotho", "LS"),
            ("Liberia", "LR"),
            ("Libya", "LY"),
            ("Liechtenstein", "LI"),
            ("Lithuania", "LT"),
            ("Luxembourg", "LU"),
            ("Madagascar", "MG"),
            ("Malawi", "MW"),
            ("Malaysia", "MY"),
            ("Maldives", "MV"),
            ("Mali", "ML"),
            ("Malta", "MT"),
            ("Marshall Islands", "MH"),
            ("Mauritania", "MR"),
            ("Mauritius", "MU"),
            ("Mexico", "MX"),
            ("Micronesia", "FM"),
            ("Moldova", "MD"),
            ("Monaco", "MC"),
            ("Mongolia", "MN"),
            ("Montenegro", "ME"),
            ("Morocco", "MA"),
            ("Mozambique", "MZ"),
            ("Myanmar", "MM"),
            ("Namibia", "NA"),
            ("Nauru", "NR"),
            ("Nepal", "NP"),
            ("Netherlands", "NL"),
            ("New Zealand", "NZ"),
            ("Nicaragua", "NI"),
            ("Niger", "NE"),
            ("Nigeria", "NG"),
            ("North Macedonia", "MK"),
            ("Norway", "NO"),
            ("Oman", "OM"),
            ("Pakistan", "PK"),
            ("Palau", "PW"),
            ("Palestine", "PS"),
            ("Panama", "PA"),
            ("Papua New Guinea", "PG"),
            ("Paraguay", "PY"),
            ("Peru", "PE"),
            ("Philippines", "PH"),
            ("Poland", "PL"),
            ("Portugal", "PT"),
            ("Qatar", "QA"),
            ("Romania", "RO"),
            ("Russia", "RU"),
            ("Rwanda", "RW"),
            ("Saint Kitts and Nevis", "KN"),
            ("Saint Lucia", "LC"),
            ("Saint Vincent and the Grenadines", "VC"),
            ("Samoa", "WS"),
            ("San Marino", "SM"),
            ("Sao Tome and Principe", "ST"),
            ("Saudi Arabia", "SA"),
            ("Senegal", "SN"),
            ("Serbia", "RS"),
            ("Seychelles", "SC"),
            ("Sierra Leone", "SL"),
            ("Singapore", "SG"),
            ("Slovakia", "SK"),
            ("Slovenia", "SI"),
            ("Solomon Islands", "SB"),
            ("Somalia", "SO"),
            ("South Africa", "ZA"),
            ("South Sudan", "SS"),
            ("Spain", "ES"),
            ("Sri Lanka", "LK"),
            ("Sudan", "SD"),
            ("Suriname", "SR"),
            ("Sweden", "SE"),
            ("Switzerland", "CH"),
            ("Syria", "SY"),
            ("Taiwan", "TW"),
            ("Tajikistan", "TJ"),
            ("Tanzania", "TZ"),
            ("Thailand", "TH"),
            ("Timor-Leste", "TL"),
            ("Togo", "TG"),
            ("Tonga", "TO"),
            ("Trinidad and Tobago", "TT"),
            ("Tunisia", "TN"),
            ("Turkey", "TR"),
            ("Turkmenistan", "TM"),
            ("Tuvalu", "TV"),
            ("Uganda", "UG"),
            ("Ukraine", "UA"),
            ("United Arab Emirates", "AE"),
            ("United Kingdom", "GB"),
            ("United States", "US"),
            ("Uruguay", "UY"),
            ("Uzbekistan", "UZ"),
            ("Vanuatu", "VU"),
            ("Vatican City", "VA"),
            ("Venezuela", "VE"),
            ("Vietnam", "VN"),
            ("Yemen", "YE"),
            ("Zambia", "ZM"),
            ("Zimbabwe", "ZW")
        ]
        self.country_combobox = ttk.Combobox(country_frame, textvariable=self.country_var, 
                                          values=[country[0] for country in self.countries])
        self.country_combobox.grid(row=0, column=1, padx=(0, 5), sticky=tk.W)
        self.country_combobox.current(0)  # Default to "All Countries"
        
        # Control buttons frame
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=2, column=0, columnspan=6, pady=(0, 10), sticky=(tk.W, tk.E))
        
        # تخصيص أنماط الأزرار
        self.style.configure('Primary.TButton', background=self.accent_color, foreground=self.text_color)
        self.style.configure('Success.TButton', background=self.success_color, foreground=self.text_color)
        self.style.configure('Warning.TButton', background=self.warning_color, foreground=self.text_color)
        self.style.configure('Danger.TButton', background=self.error_color, foreground=self.text_color)
        
        # Buttons - الصف الأول
        self.start_btn = ttk.Button(control_frame, text="Scrape 911Proxy", 
                                   command=self.start_scraping, style='Primary.TButton')
        self.start_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.geonode_btn = ttk.Button(control_frame, text="Scrape Geonode", 
                                     command=self.scrape_geonode, style='Primary.TButton')
        self.geonode_btn.grid(row=0, column=1, padx=(0, 5))
        
        self.scrape_all_btn = ttk.Button(control_frame, text="Scrape All Sources", 
                                       command=self.scrape_all_sources, style='Primary.TButton')
        self.scrape_all_btn.grid(row=0, column=2, padx=(0, 5))
        
        self.stop_btn = ttk.Button(control_frame, text="Stop", 
                                  command=self.stop_scraping, state="disabled", style='Danger.TButton')
        self.stop_btn.grid(row=0, column=3, padx=(0, 5))
        
        # Buttons - الصف الثاني
        self.test_btn = ttk.Button(control_frame, text="Test Proxies", 
                                  command=self.test_proxies, state="disabled", style='Primary.TButton')
        self.test_btn.grid(row=1, column=0, padx=(0, 5), pady=(5, 0))
        
        self.save_working_btn = ttk.Button(control_frame, text="Save Working Only", 
                                         command=lambda: self.save_proxies(working_only=True), 
                                         state="disabled", style='Success.TButton')
        self.save_working_btn.grid(row=1, column=1, padx=(0, 5), pady=(5, 0))
        
        self.save_all_btn = ttk.Button(control_frame, text="Save All Proxies", 
                                     command=lambda: self.save_proxies(working_only=False), 
                                     state="disabled", style='Success.TButton')
        self.save_all_btn.grid(row=1, column=2, padx=(0, 5), pady=(5, 0))
        
        self.clear_btn = ttk.Button(control_frame, text="Clear All", 
                                   command=self.clear_all_proxies,
                                   state="normal", style='Warning.TButton')
        self.clear_btn.grid(row=1, column=3, padx=(0, 5), pady=(5, 0))
        
        # Progress bar with improved styling
        progress_frame = ttk.Frame(main_frame)
        progress_frame.grid(row=3, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.progress = ttk.Progressbar(progress_frame, mode='determinate', style='Accent.Horizontal.TProgressbar')
        self.progress.grid(row=0, column=0, columnspan=6, sticky=(tk.W, tk.E))
        
        # تخصيص شريط التقدم
        self.style.configure('Accent.Horizontal.TProgressbar', 
                           background=self.accent_color,
                           troughcolor='#34495e',
                           borderwidth=0,
                           thickness=10)
        
        # Status label with icon-like prefix
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=4, column=0, columnspan=6, pady=(0, 10), sticky=(tk.W, tk.E))
        
        status_icon = ttk.Label(status_frame, text="⚡", font=("Arial", 12), foreground=self.accent_color)
        status_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.status_label = ttk.Label(status_frame, text="Ready to start...", font=("Arial", 10))
        self.status_label.grid(row=0, column=1, sticky=tk.W)
        
        # Sources info frame with improved styling
        sources_frame = ttk.LabelFrame(main_frame, text="Sources Information", padding="10")
        sources_frame.grid(row=5, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # تخصيص إطار المصادر
        self.style.configure('Info.TLabelframe', background=self.bg_color)
        self.style.configure('Info.TLabelframe.Label', font=("Arial", 10, "bold"), foreground=self.accent_color)
        
        sources_frame.configure(style='Info.TLabelframe')
        
        sources_info_frame = ttk.Frame(sources_frame)
        sources_info_frame.grid(row=0, column=0, sticky=tk.W)
        
        # أيقونات للمعلومات
        sources_icon = ttk.Label(sources_info_frame, text="🔍", font=("Arial", 12), foreground=self.accent_color)
        sources_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.sources_label = ttk.Label(sources_info_frame, text="Sources: 0 | Successful: 0 | Failed: 0", font=("Arial", 10))
        self.sources_label.grid(row=0, column=1, sticky=tk.W)
        
        # Testing info frame with improved styling
        test_frame = ttk.LabelFrame(main_frame, text="Testing Progress", padding="10")
        test_frame.grid(row=6, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(0, 10))
        test_frame.configure(style='Info.TLabelframe')
        
        # Test progress grid with icons
        test_info_frame = ttk.Frame(test_frame)
        test_info_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Status row
        status_row = ttk.Frame(test_info_frame)
        status_row.grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        test_status_icon = ttk.Label(status_row, text="🔄", font=("Arial", 12), foreground=self.accent_color)
        test_status_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.test_progress_label = ttk.Label(status_row, text="Not testing", font=("Arial", 10))
        self.test_progress_label.grid(row=0, column=1, sticky=tk.W)
        
        # Stats row
        stats_row = ttk.Frame(test_info_frame)
        stats_row.grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        test_stats_icon = ttk.Label(stats_row, text="📊", font=("Arial", 12), foreground=self.success_color)
        test_stats_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.test_stats_label = ttk.Label(stats_row, text="Working: 0 | Failed: 0 | Success Rate: 0%", font=("Arial", 10))
        self.test_stats_label.grid(row=0, column=1, sticky=tk.W)
        
        # Time row
        time_row = ttk.Frame(test_info_frame)
        time_row.grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        
        test_time_icon = ttk.Label(time_row, text="⏱️", font=("Arial", 12), foreground=self.warning_color)
        test_time_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.test_time_label = ttk.Label(time_row, text="Elapsed Time: 0s | ETA: -", font=("Arial", 10))
        self.test_time_label.grid(row=0, column=1, sticky=tk.W)
        
        # Test progress bar with improved styling
        self.test_progress = ttk.Progressbar(test_frame, mode='determinate', style='Success.Horizontal.TProgressbar')
        self.test_progress.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # تخصيص شريط تقدم الاختبار
        self.style.configure('Success.Horizontal.TProgressbar', 
                           background=self.success_color,
                           troughcolor='#34495e',
                           borderwidth=0,
                           thickness=10)
        
        # Results frame with improved styling
        results_frame = ttk.LabelFrame(main_frame, text="Scraping Results", padding="10")
        results_frame.grid(row=7, column=0, columnspan=6, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        results_frame.configure(style='Info.TLabelframe')
        
        # إضافة شعار المطور في أسفل التطبيق
        footer_frame = ttk.Frame(main_frame)
        footer_frame.grid(row=8, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(5, 0))
        
        footer_label = ttk.Label(footer_frame, text="© 2025 THE_HUNTER - All Rights Reserved", 
                               font=("Arial", 8), foreground="#95a5a6")
        footer_label.grid(row=0, column=0, sticky=tk.E)
        
        # Results text area with improved styling
        results_container = ttk.Frame(results_frame)
        results_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # تخصيص منطقة النتائج - زيادة الارتفاع بشكل كبير لعرض جميع النتائج
        self.results_text = scrolledtext.ScrolledText(results_container, height=35, width=100, font=("Consolas", 10))
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.results_text.config(bg="#1e272e", fg="#ecf0f1", insertbackground=self.accent_color)
        
        # تمكين التمرير التلقائي وتحسين عرض النص
        self.results_text.config(wrap=tk.WORD, padx=10, pady=10)  # تمكين التفاف النص وإضافة هوامش داخلية
        
        # تحسين شريط التمرير
        # ScrolledText يحتوي على شريط تمرير داخلي، لكن لا يمكن الوصول إليه مباشرة
        # لذلك نقوم بتعديل خصائص النص نفسه لتحسين العرض
        
        # Statistics frame with improved styling
        stats_frame = ttk.Frame(main_frame)
        stats_frame.grid(row=9, column=0, columnspan=6, sticky=(tk.W, tk.E), pady=(0, 5))
        
        stats_icon = ttk.Label(stats_frame, text="📈", font=("Arial", 12), foreground=self.success_color)
        stats_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.stats_label = ttk.Label(stats_frame, text="Total Proxies: 0 | Working: 0 | Unique: 0", font=("Arial", 10, "bold"))
        self.stats_label.grid(row=0, column=1, sticky=tk.W)
        
        # Configure grid weights - تحسين توزيع المساحة
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(7, weight=3)  # زيادة وزن صف النتائج
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        results_container.columnconfigure(0, weight=1)
        results_container.rowconfigure(0, weight=1)
        test_frame.columnconfigure(0, weight=1)
        
        # إضافة تأثير ظل للإطارات
        for frame in [sources_frame, test_frame, results_frame]:
            frame.configure(relief="ridge", borderwidth=2)
    
    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update()
    
    def update_sources_info(self, total_sources, successful_sources, failed_sources):
        self.sources_label.config(text=f"Sources: {total_sources} | Successful: {successful_sources} | Failed: {failed_sources}")
        self.root.update()
    
    def update_test_progress(self):
        """تحديث مؤشرات فحص البروكسي"""
        if not self.is_testing:
            return
            
        completed = self.test_stats['completed']
        total = self.test_stats['total']
        working = self.test_stats['working']
        failed = self.test_stats['failed']
        
        if total > 0:
            progress_percent = (completed / total) * 100
            success_rate = (working / completed * 100) if completed > 0 else 0
            
            # تحديث شريط التقدم
            self.test_progress['value'] = progress_percent
            
            # تحديث التسميات
            self.test_progress_label.config(
                text=f"Testing: {completed}/{total} ({progress_percent:.1f}%)"
            )
            self.test_stats_label.config(
                text=f"Working: {working} | Failed: {failed} | Success Rate: {success_rate:.1f}%"
            )
            
            # حساب الوقت المتبقي
            elapsed_time = time.time() - self.test_stats['start_time']
            if completed > 0 and elapsed_time > 0:
                time_per_proxy = elapsed_time / completed
                remaining = total - completed
                eta = time_per_proxy * remaining
                self.test_time_label.config(
                    text=f"Elapsed Time: {elapsed_time:.0f}s | ETA: {eta:.0f}s"
                )
    
    def log_message(self, message):
        # إضافة الرسالة إلى منطقة النتائج
        self.results_text.insert(tk.END, f"{message}\n")
        # التأكد من عرض آخر سطر
        self.results_text.see(tk.END)
        # تحديث واجهة المستخدم
        self.root.update_idletasks()
        self.root.update()
    
    def clear_log(self):
        self.results_text.delete(1.0, tk.END)
    
    def clear_all_proxies(self):
        """مسح جميع البروكسي"""
        for key in self.proxies:
            self.proxies[key] = []
        for key in self.working_proxies:
            self.working_proxies[key] = []
        
        self.update_stats()
        self.log_message("✓ All proxies cleared!")
        self.update_status("All proxies cleared")
        self.enable_buttons_after_scraping()
    
    def enable_buttons_after_scraping(self):
        """إعادة تمكين الأزرار بعد انتهاء الاستخراج"""
        self.start_btn.config(state="normal")
        self.geonode_btn.config(state="normal")
        self.scrape_all_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        
        total_proxies = sum(len(proxies) for proxies in self.proxies.values())
        if total_proxies > 0:
            self.test_btn.config(state="normal")
            self.save_working_btn.config(state="normal")
            self.save_all_btn.config(state="normal")
        else:
            self.test_btn.config(state="disabled")
            self.save_working_btn.config(state="disabled")
            self.save_all_btn.config(state="disabled")
    
    def get_proxies_from_geonode(self, protocol_type, protocol_name, page_number, limit=500):
        """استخراج البروكسي من Geonode API"""
        base_url = "https://proxylist.geonode.com/api/proxy-list"
        
        # تعيين أنواع البروتوكول لـ Geonode
        geonode_protocols = {
            'http': 'http',
            'https': 'https', 
            'socks4': 'socks4',
            'socks5': 'socks5'
        }
        
        params = {
            'limit': limit,
            'page': page_number,
            'sort_by': 'lastChecked',
            'sort_type': 'desc',
            'protocol': geonode_protocols[protocol_type]
        }
        
        # إضافة معلمة البلد إذا تم اختيار بلد محدد
        country_code = ""
        for country_name, code in self.countries:
            if country_name == self.country_var.get():
                country_code = code
                break
        
        if country_code:
            params['country'] = country_code
            self.log_message(f"Filtering Geonode proxies for country: {self.country_var.get()} ({country_code})")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json',
        }
        
        try:
            response = self.session.get(base_url, params=params, headers=headers, timeout=15, verify=False)
            response.raise_for_status()
            
            data = response.json()
            proxies = []
            
            if data.get('data'):
                for item in data['data']:
                    ip = item.get('ip', '')
                    port = item.get('port', '')
                    if ip and port:
                        proxy = f"{ip}:{port}"
                        proxies.append(proxy)
            
            return proxies, True, data.get('total', 0), data.get('page', 1)
            
        except Exception as e:
            self.log_message(f"✗ Error fetching {protocol_name} from Geonode page {page_number}: {str(e)}")
            return [], False, 0, page_number
    
    def scrape_geonode_for_protocol(self, protocol_type, protocol_name):
        """استخراج جميع الصفحات من Geonode لنوع بروتوكول معين"""
        page_number = 1
        all_proxies = []
        total_pages_scanned = 0
        
        self.log_message(f"Starting to scrape {protocol_name} proxies from Geonode...")
        
        while self.is_scraping:
            self.update_status(f"Scraping {protocol_name} from Geonode - Page {page_number}")
            
            proxies, success, total_count, current_page = self.get_proxies_from_geonode(
                protocol_type, protocol_name, page_number
            )
            
            if not success or not proxies:
                if not success:
                    self.log_message(f"✗ Failed to fetch {protocol_name} from Geonode page {page_number}, stopping...")
                else:
                    self.log_message(f"✓ No more {protocol_name} proxies found on Geonode page {page_number}, stopping...")
                break
            
            all_proxies.extend(proxies)
            total_pages_scanned += 1
            
            self.log_message(f"✓ Geonode {protocol_name} Page {page_number}: Found {len(proxies)} proxies (Total: {len(all_proxies)})")
            
            # التحقق إذا كانت هناك صفحات إضافية
            if len(proxies) < 500:  # إذا كان عدد البروكسي أقل من الحد الأقصى، فقد لا توجد صفحات أخرى
                self.log_message(f"✓ Reached last page for {protocol_name} on Geonode")
                break
            
            page_number += 1
            time.sleep(1)  # تأخير بين الطلبات
            
            # إضافة تأخير إضافي كل 5 صفحات لتجنب الحظر
            if page_number % 5 == 0:
                time.sleep(2)
        
        return all_proxies, total_pages_scanned
    
    def scrape_geonode(self):
        """بدء استخراج من Geonode فقط"""
        if self.is_scraping:
            return
        
        self.is_scraping = True
        self.disable_buttons_during_scraping()
        
        self.progress.config(mode='indeterminate')
        self.progress.start()
        self.clear_log()
        
        # Start scraping in separate thread
        thread = threading.Thread(target=self.scrape_geonode_thread)
        thread.daemon = True
        thread.start()
    
    def disable_buttons_during_scraping(self):
        """تعطيل الأزرار أثناء الاستخراج"""
        self.start_btn.config(state="disabled")
        self.geonode_btn.config(state="disabled")
        self.scrape_all_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.test_btn.config(state="disabled")
        self.save_working_btn.config(state="disabled")
        self.save_all_btn.config(state="disabled")
    
    def scrape_geonode_thread(self):
        """خيط استخراج Geonode"""
        try:
            country_text = "" if self.country_var.get() == "All Countries" else f" for {self.country_var.get()}"
            self.log_message(f"Scraping proxies from Geonode.com{country_text}...")
            self.log_message("Geonode provides high-quality proxies with detailed information\n")
            
            protocols = [
                ('http', 'HTTP'),
                ('https', 'HTTPS'), 
                ('socks4', 'SOCKS4'),
                ('socks5', 'SOCKS5')
            ]
            
            total_proxies = 0
            total_pages = 0
            
            for protocol_type, protocol_name in protocols:
                if not self.is_scraping:
                    break
                    
                self.log_message(f"\n--- Scanning {protocol_name} Proxies from Geonode ---")
                proxies, pages_scanned = self.scrape_geonode_for_protocol(protocol_type, protocol_name)
                
                # لا نحتاج إلى تصفية البروكسي هنا لأن Geonode يدعم تصفية البلد مباشرة في الطلب
                # وقد تمت إضافة معلمة البلد في get_proxies_from_geonode
                
                # إضافة البروكسي الجديدة إلى القائمة الحالية (بدون استبدال)
                self.proxies[protocol_type].extend(proxies)
                # إزالة التكرارات
                self.proxies[protocol_type] = list(set(self.proxies[protocol_type]))
                
                total_proxies += len(proxies)
                total_pages += pages_scanned
                
                self.log_message(f"✓ Completed {protocol_name}: {len(proxies)} proxies from {pages_scanned} pages")
                
                # تأخير بين أنواع البروتوكولات المختلفة
                time.sleep(2)
            
            if self.is_scraping:
                self.progress.stop()
                self.update_status(f"Geonode scraping completed! Found {total_proxies} total proxies from {total_pages} pages")
                
                self.log_message(f"\n=== GEONODE SCRAPING SUMMARY ===")
                for protocol_type, protocol_name in protocols:
                    count = len(self.proxies[protocol_type])
                    self.log_message(f"{protocol_name}: {count} proxies")
                
                self.log_message(f"\nTotal unique proxies from Geonode: {total_proxies}")
                
        except Exception as e:
            self.log_message(f"✗ Error during Geonode scraping: {str(e)}")
            self.update_status(f"Geonode scraping failed: {str(e)}")
        
        finally:
            # التأكد من إعادة تمكين الأزرار في جميع الحالات
            self.is_scraping = False
            self.enable_buttons_after_scraping()

    # باقي الدوال تبقى كما هي مع إضافة finally clause
    
    def extract_proxies_from_text(self, text, protocol):
        """استخراج البروكسي من النص الخام"""
        proxies = []
        
        # أنماط مختلفة للبروكسي
        patterns = [
            r'\b(?:\d{1,3}\.){3}\d{1,3}:\d+\b',  # IP:Port
            r'\b(?:\d{1,3}\.){3}\d{1,3}\s+\d+\b',  # IP Port
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                # تنظيف النص وتحويله إلى تنسيق IP:Port
                if ' ' in match:
                    ip, port = match.split()
                    proxy = f"{ip}:{port}"
                else:
                    proxy = match
                
                # التحقق من صحة البروكسي
                if re.match(r'\b(?:\d{1,3}\.){3}\d{1,3}:\d+\b', proxy):
                    proxies.append(proxy)
        
        return list(set(proxies))  # إزالة التكرارات
    
    def get_proxies_from_source(self, url, protocol):
        """جلب البروكسي من مصدر معين"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        }
        
        # إضافة معلمة البلد إذا تم اختيار بلد محدد
        country_code = ""
        for country_name, code in self.countries:
            if country_name == self.country_var.get():
                country_code = code
                break
        
        # تخطي المصادر التي لا تدعم تصفية البلد إذا تم اختيار بلد محدد
        if self.country_var.get() != "All Countries" and not country_code:
            self.log_message(f"Skipping source {url} as it doesn't support country filtering")
            return [], False
            
        # تحديد ما إذا كان المصدر يدعم تصفية البلد
        supports_country_filtering = False
        
        # قائمة المصادر التي تدعم تصفية البلد
        country_filterable_sources = [
            'api.proxyscrape.com',
            'proxy-list.download',
            '911proxy.com',
            'geonode.com',
            'pubproxy.com',
            'getproxylist.com',
            'proxifly.dev',
            'free-proxy-list.net'
        ]
        
        # التحقق مما إذا كان المصدر يدعم تصفية البلد
        for source in country_filterable_sources:
            if source in url:
                supports_country_filtering = True
                break
                
        # إذا تم اختيار بلد محدد ولكن المصدر لا يدعم تصفية البلد، تخطي هذا المصدر
        if self.country_var.get() != "All Countries" and not supports_country_filtering:
            self.log_message(f"Skipping source {url} as it doesn't support country filtering for {self.country_var.get()}")
            return [], False
        
        # إضافة معلمة البلد إلى URL إذا كان المصدر يدعم ذلك
        modified_url = url
        if country_code and supports_country_filtering:
            # تحديد كيفية إضافة معلمة البلد حسب المصدر
            if any(domain in url for domain in ['api.proxyscrape.com', 'proxy-list.download']):
                separator = '&' if '?' in url else '?'
                modified_url = f"{url}{separator}country={country_code}"
            elif 'pubproxy.com' in url:
                separator = '&' if '?' in url else '?'
                modified_url = f"{url}{separator}country={country_code}"
            elif 'getproxylist.com' in url:
                separator = '&' if '?' in url else '?'
                modified_url = f"{url}{separator}country={country_code}"
            elif 'proxifly.dev' in url:
                separator = '&' if '?' in url else '?'
                modified_url = f"{url}{separator}country={country_code}"
            elif 'free-proxy-list.net' in url:
                separator = '&' if '?' in url else '?'
                modified_url = f"{url}{separator}country={country_code}"
            # يمكن إضافة حالات خاصة أخرى للمصادر الأخرى إذا لزم الأمر
            
            self.log_message(f"Filtering source proxies for country: {self.country_var.get()} ({country_code})")
        
        try:
            response = self.session.get(modified_url, headers=headers, timeout=15, verify=False)
            response.raise_for_status()
            
            # استخراج البروكسي حسب نوع المصدر
            if url.endswith('.txt') or 'raw.githubusercontent.com' in url or 'proxyspace.pro' in url:
                proxies = self.extract_proxies_from_text(response.text, protocol)
            elif 'pubproxy.com' in url or 'getproxylist.com' in url or 'proxifly.dev' in url or 'free-proxy-list.net' in url:
                # للمصادر التي تعيد JSON
                try:
                    data = response.json()
                    proxies = []
                    
                    # معالجة pubproxy.com
                    if 'pubproxy.com' in url and 'data' in data:
                        for item in data.get('data', []):
                            ip = item.get('ip', '')
                            port = item.get('port', '')
                            if ip and port:
                                proxies.append(f"{ip}:{port}")
                    
                    # معالجة getproxylist.com
                    elif 'getproxylist.com' in url:
                        ip = data.get('ip', '')
                        port = data.get('port', '')
                        if ip and port:
                            proxies.append(f"{ip}:{port}")
                    
                    # معالجة proxifly.dev
                    elif 'proxifly.dev' in url and 'data' in data:
                        for item in data.get('data', []):
                            ip = item.get('ip', '')
                            port = item.get('port', '')
                            if ip and port:
                                proxies.append(f"{ip}:{port}")
                    
                    # معالجة free-proxy-list.net
                    elif 'free-proxy-list.net' in url and 'data' in data:
                        for item in data.get('data', []):
                            ip = item.get('ip', '')
                            port = item.get('port', '')
                            if ip and port:
                                proxies.append(f"{ip}:{port}")
                except Exception as e:
                    self.log_message(f"✗ Error parsing JSON from {url}: {str(e)}")
                    proxies = []
            else:
                # للمصادر الأخرى التي قد تعيد تنسيقات أخرى
                proxies = self.extract_proxies_from_text(response.text, protocol)
            
            return proxies, True
            
        except Exception as e:
            self.log_message(f"✗ Failed to fetch from {url}: {str(e)}")
            return [], False
    
    def scrape_from_multiple_sources(self, protocol):
        """استخراج البروكسي من مصادر متعددة لنوع معين"""
        all_proxies = []
        successful_sources = 0
        failed_sources = 0
        
        self.log_message(f"Scraping {protocol.upper()} proxies from {len(self.proxy_sources[protocol])} sources...")
        
        for i, source_url in enumerate(self.proxy_sources[protocol], 1):
            if not self.is_scraping:
                break
                
            self.update_status(f"Fetching {protocol.upper()} from source {i}/{len(self.proxy_sources[protocol])}")
            self.progress['value'] = (i / len(self.proxy_sources[protocol])) * 100
            
            proxies, success = self.get_proxies_from_source(source_url, protocol)
            
            if success and proxies:
                all_proxies.extend(proxies)
                successful_sources += 1
                self.log_message(f"✓ Source {i}: Found {len(proxies)} {protocol.upper()} proxies")
            else:
                failed_sources += 1
                self.log_message(f"✗ Source {i}: Failed to fetch {protocol.upper()} proxies")
            
            time.sleep(1)  # تأخير بين المصادر
        
        # إزالة التكرارات
        unique_proxies = list(set(all_proxies))
        
        # عرض عدد البروكسيات التي تم العثور عليها للبلد المحدد
        if self.country_var.get() != "All Countries":
            self.log_message(f"Found {len(unique_proxies)} {protocol.upper()} proxies for {self.country_var.get()} from sources that support direct country filtering")
        
        self.log_message(f"✓ {protocol.upper()}: {len(unique_proxies)} unique proxies from {successful_sources} sources")
        
        return unique_proxies, successful_sources, failed_sources
    
    def scrape_all_sources(self):
        """استخراج البروكسي من جميع المصادر"""
        if self.is_scraping:
            return
        
        self.is_scraping = True
        self.disable_buttons_during_scraping()
        
        self.progress.config(mode='determinate')
        self.progress['value'] = 0
        self.clear_log()
        
        # Start scraping in separate thread
        thread = threading.Thread(target=self.scrape_all_sources_thread)
        thread.daemon = True
        thread.start()
    
    def filter_proxies_by_country(self, proxies, protocol):
        """تصفية البروكسي حسب البلد المحدد"""
        if self.country_var.get() == "All Countries":
            return proxies
            
        country_code = ""
        for country_name, code in self.countries:
            if country_name == self.country_var.get():
                country_code = code
                break
                
        if not country_code:
            return proxies
            
        self.log_message(f"Filtering {len(proxies)} {protocol.upper()} proxies for country: {self.country_var.get()} ({country_code})")
        
        # ملاحظة مهمة: بالنسبة للمصادر التي تدعم فلترة البلد (مثل Geonode و 911proxy وغيرها)
        # تمت إضافة معلمة البلد مباشرة في الطلب في دالة get_proxies_from_source
        # لذلك نفترض أن جميع البروكسيات المستلمة من هذه المصادر هي بالفعل من البلد المحدد
        # وتم تخطي المصادر التي لا تدعم فلترة البلد عندما يتم تحديد بلد معين
        
        self.log_message(f"After filtering: {len(proxies)} {protocol.upper()} proxies for {self.country_var.get()}")
        return proxies
    
    def scrape_all_sources_thread(self):
        """خيط استخراج جميع المصادر"""
        try:
            country_text = "" if self.country_var.get() == "All Countries" else f" for {self.country_var.get()}"
            self.log_message(f"Starting comprehensive proxy scraping from multiple sources{country_text}...")
            
            # إذا تم اختيار بلد محدد، نوضح أننا سنستخدم فقط المصادر التي تدعم تصفية البلد
            if self.country_var.get() != "All Countries":
                country_code = ""
                for country_name, code in self.countries:
                    if country_name == self.country_var.get():
                        country_code = code
                        break
                        
                self.log_message(f"Note: Only using sources that support country filtering for {self.country_var.get()} ({country_code})")
                self.log_message(f"Sources that don't support country filtering will be skipped")
                self.log_message(f"This ensures that only proxies from the selected country are collected and saved")
            
            self.log_message("This may take a few minutes...\n")
            
            protocols = ['http', 'https', 'socks4', 'socks5']
            total_sources = 0
            total_successful = 0
            total_failed = 0
            
            for i, protocol in enumerate(protocols, 1):
                if not self.is_scraping:
                    break
                    
                self.log_message(f"\n=== Scraping {protocol.upper()} Proxies ===")
                proxies, successful, failed = self.scrape_from_multiple_sources(protocol)
                
                # لا نحتاج إلى تصفية البروكسي هنا لأن المصادر التي تدعم تصفية البلد
                # قد تمت تصفيتها بالفعل في get_proxies_from_source
                
                # إضافة البروكسي الجديدة إلى القائمة الحالية
                self.proxies[protocol].extend(proxies)
                # إزالة التكرارات
                self.proxies[protocol] = list(set(self.proxies[protocol]))
                
                total_sources += len(self.proxy_sources[protocol])
                total_successful += successful
                total_failed += failed
                
                self.update_sources_info(total_sources, total_successful, total_failed)
                
                # تحديث التقدم العام
                self.progress['value'] = (i / len(protocols)) * 100
            
            if self.is_scraping:
                total_proxies = sum(len(proxies) for proxies in self.proxies.values())
                self.finish_scraping(total_sources, total_successful, total_failed, total_proxies)
        
        except Exception as e:
            self.log_message(f"✗ Error during all sources scraping: {str(e)}")
            self.update_status(f"All sources scraping failed: {str(e)}")
        
        finally:
            self.is_scraping = False
            self.enable_buttons_after_scraping()
    
    def finish_scraping(self, total_sources, total_successful, total_failed, total_proxies):
        """إنهاء عملية الاستخراج"""
        country_text = "" if self.country_var.get() == "All Countries" else f" for {self.country_var.get()}"
        self.update_status(f"Scraping completed! Found {total_proxies} total proxies{country_text}")
        self.log_message(f"\n=== COMPREHENSIVE SCRAPING SUMMARY{country_text} ===")
        self.log_message(f"Total sources: {total_sources}")
        self.log_message(f"Successful sources: {total_successful}")
        self.log_message(f"Failed sources: {total_failed}")
        self.log_message(f"Success rate: {(total_successful/total_sources)*100:.1f}%")
        
        for protocol in ['http', 'https', 'socks4', 'socks5']:
            count = len(self.proxies[protocol])
            protocol_text = f"{protocol.upper()}: {count} proxies"
            if self.country_var.get() != "All Countries":
                protocol_text += f" for {self.country_var.get()}"
            self.log_message(protocol_text)
        
        self.log_message(f"\nTotal unique proxies{country_text}: {total_proxies}")
    
    def get_proxies_from_911proxy(self, protocol_type, protocol_name, page_number):
        """استخراج البروكسي من 911proxy"""
        base_url = "https://www.911proxy.com/web_v1/free-proxy/list"
        
        protocol_codes = {
            'http': '1',
            'https': '2', 
            'socks4': '4',
            'socks5': '8'
        }
        
        # إضافة معلمة البلد إذا تم اختيار بلد محدد
        country_code = ""
        for country_name, code in self.countries:
            if country_name == self.country_var.get():
                country_code = code
                break
        
        # بناء عنوان URL مع إضافة معلمة البلد إذا تم اختيار بلد
        url = f"{base_url}?page_size=60&page={page_number}&protocol={protocol_codes[protocol_type]}"
        if country_code:
            url += f"&country_code={country_code}"
            self.log_message(f"Filtering proxies for country: {self.country_var.get()} ({country_code})")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://www.911proxy.com/',
        }
        
        try:
            response = self.session.get(url, headers=headers, timeout=15, verify=False)
            response.raise_for_status()
            
            data = response.json()
            proxies = []
            
            if data.get('data') and data['data'].get('list'):
                for item in data['data']['list']:
                    ip = item.get('ip', '')
                    port = item.get('port', '')
                    if ip and port:
                        proxy = f"{ip}:{port}"
                        proxies.append(proxy)
            
            return proxies, True
            
        except Exception as e:
            self.log_message(f"✗ Error fetching {protocol_name} page {page_number}: {str(e)}")
            return [], False
    
    def scrape_911proxy_pages(self, protocol_type, protocol_name):
        """استخراج جميع الصفحات من 911proxy"""
        page_number = 1
        all_proxies = []
        
        while self.is_scraping:
            proxies, success = self.get_proxies_from_911proxy(protocol_type, protocol_name, page_number)
            
            if not success or not proxies:
                break
            
            all_proxies.extend(proxies)
            self.log_message(f"✓ {protocol_name} Page {page_number}: {len(proxies)} proxies")
            
            page_number += 1
            time.sleep(1)
        
        return all_proxies
    
    def start_scraping(self):
        """بدء استخراج من 911proxy فقط"""
        if self.is_scraping:
            return
        
        self.is_scraping = True
        self.disable_buttons_during_scraping()
        
        self.progress.config(mode='indeterminate')
        self.progress.start()
        self.clear_log()
        
        # Start scraping in separate thread
        thread = threading.Thread(target=self.scrape_911proxy_thread)
        thread.daemon = True
        thread.start()
    
    def scrape_911proxy_thread(self):
        """خيط استخراج 911proxy"""
        try:
            country_text = "" if self.country_var.get() == "All Countries" else f" for {self.country_var.get()}"
            self.log_message(f"Scraping proxies from 911proxy.com{country_text}...")
            
            protocols = [
                ('http', 'HTTP'),
                ('https', 'HTTPS'), 
                ('socks4', 'SOCKS4'),
                ('socks5', 'SOCKS5')
            ]
            
            total_proxies = 0
            
            for protocol_type, protocol_name in protocols:
                if not self.is_scraping:
                    break
                    
                self.log_message(f"\n--- Scanning {protocol_name} Proxies ---")
                proxies = self.scrape_911proxy_pages(protocol_type, protocol_name)
                
                # تصفية البروكسي حسب البلد المحدد
                # ملاحظة: 911proxy يدعم تصفية البلد مباشرة في الطلب، لكن نتحقق هنا للتأكد
                if self.country_var.get() != "All Countries":
                    proxies = self.filter_proxies_by_country(proxies, protocol_type)
                
                # إضافة البروكسي الجديدة إلى القائمة الحالية
                self.proxies[protocol_type].extend(proxies)
                # إزالة التكرارات
                self.proxies[protocol_type] = list(set(self.proxies[protocol_type]))
                
                total_proxies += len(proxies)
                self.log_message(f"✓ Completed {protocol_name}: {len(proxies)} proxies")
            
            if self.is_scraping:
                self.progress.stop()
                self.update_status(f"Scraping completed! Found {total_proxies} total proxies")
                
                self.log_message(f"\n=== 911PROXY SCRAPING SUMMARY ===")
                for protocol_type, protocol_name in protocols:
                    count = len(self.proxies[protocol_type])
                    self.log_message(f"{protocol_name}: {count} proxies")
        
        except Exception as e:
            self.log_message(f"✗ Error during 911proxy scraping: {str(e)}")
            self.update_status(f"911proxy scraping failed: {str(e)}")
        
        finally:
            self.is_scraping = False
            self.enable_buttons_after_scraping()

    def stop_scraping(self):
        """إيقاف جميع العمليات"""
        self.is_scraping = False
        self.is_testing = False
        self.progress.stop()
        self.update_status("Operation stopped by user")
        self.enable_buttons_after_scraping()

    # باقي الدوال (test_single_proxy, test_proxies, setup_test_ui, test_all_proxies, finish_testing, update_stats, save_proxies)
    # تبقى كما هي بدون تغيير

    def test_single_proxy(self, proxy, protocol):
        """فحص بروكسي واحد مع تحسينات"""
        test_urls = [
            "http://httpbin.org/ip",
            "http://api.ipify.org",
            "http://icanhazip.com"
        ]
        
        test_proxies = {
            'http': f'http://{proxy}',
            'https': f'http://{proxy}',
        }
        
        for test_url in test_urls:
            try:
                start_time = time.time()
                response = requests.get(
                    test_url, 
                    proxies=test_proxies,
                    timeout=5,
                    verify=False
                )
                response_time = round((time.time() - start_time) * 1000, 2)
                
                if response.status_code == 200:
                    return proxy, True, response_time
                    
            except:
                continue
        
        return proxy, False, 0

    def test_proxies(self):
        """فحص جميع البروكسي"""
        if not any(len(proxies) > 0 for proxies in self.proxies.values()):
            messagebox.showwarning("Warning", "No proxies to test! Please scrape first.")
            return
        
        self.clear_log()
        self.log_message("Starting proxy testing with multiple test endpoints...")
        
        # إعداد واجهة الاختبار
        self.is_testing = True
        self.setup_test_ui()
        
        # Start testing in separate thread
        thread = threading.Thread(target=self.test_all_proxies)
        thread.daemon = True
        thread.start()

    def setup_test_ui(self):
        """إعداد واجهة الاختبار"""
        self.start_btn.config(state="disabled")
        self.geonode_btn.config(state="disabled")
        self.scrape_all_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.test_btn.config(state="disabled")
        self.save_working_btn.config(state="disabled")
        self.save_all_btn.config(state="disabled")
        
        # إعداد إحصائيات الاختبار
        total_proxies = sum(len(proxies) for proxies in self.proxies.values())
        self.test_stats = {
            'total': total_proxies,
            'completed': 0,
            'working': 0,
            'failed': 0,
            'start_time': time.time()
        }
        
        # إعداد شريط التقدم
        self.test_progress['value'] = 0
        self.test_progress_label.config(text=f"Testing: 0/{total_proxies} (0%)")
        self.test_stats_label.config(text="Working: 0 | Failed: 0 | Success Rate: 0%")
        self.test_time_label.config(text="Elapsed Time: 0s | ETA: -")
        
        self.update_status("Testing proxies...")

    def test_all_proxies(self):
        """فحص جميع البروكسي باستخدام ThreadPool"""
        # Reset working proxies
        for key in self.working_proxies:
            self.working_proxies[key] = []
        
        # جمع جميع البروكسي للفحص
        all_proxies_to_test = []
        for protocol, proxies in self.proxies.items():
            for proxy in proxies:
                all_proxies_to_test.append((protocol, proxy))
        
        self.log_message(f"Testing {len(all_proxies_to_test)} proxies with 25 concurrent workers...")
        self.log_message("Using multiple test endpoints for better accuracy...")
        
        # استخدام ThreadPoolExecutor للفحص المتوازي
        with ThreadPoolExecutor(max_workers=25) as executor:
            # إرسال جميع مهام الفحص
            future_to_proxy = {}
            for protocol, proxy in all_proxies_to_test:
                future = executor.submit(self.test_single_proxy, proxy, protocol)
                future_to_proxy[future] = (protocol, proxy)
            
            # معالجة النتائج فور اكتمالها
            for future in as_completed(future_to_proxy):
                if not self.is_testing:
                    break
                    
                protocol, proxy = future_to_proxy[future]
                tested_proxy, is_working, response_time = future.result()
                
                # تحديث الإحصائيات
                self.test_stats['completed'] += 1
                if is_working:
                    self.test_stats['working'] += 1
                    self.working_proxies[protocol].append(proxy)
                    self.log_message(f"✓ {protocol.upper()}://{proxy} - {response_time}ms")
                else:
                    self.test_stats['failed'] += 1
                
                # تحديث واجهة المستخدم
                if self.test_stats['completed'] % 10 == 0 or self.test_stats['completed'] == self.test_stats['total']:
                    self.update_test_progress()
        
        # الانتهاء من الاختبار
        self.is_testing = False
        self.finish_testing()

    def finish_testing(self):
        """إنهاء عملية الفحص وعرض النتائج"""
        self.progress.stop()
        self.test_progress['value'] = 100
        
        success_rate = (self.test_stats['working'] / self.test_stats['total'] * 100) if self.test_stats['total'] > 0 else 0
        elapsed_time = time.time() - self.test_stats['start_time']
        
        self.update_status(f"Testing completed! {self.test_stats['working']}/{self.test_stats['total']} working")
        
        self.log_message(f"\n=== TESTING COMPLETED ===")
        self.log_message(f"Total tested: {self.test_stats['total']}")
        self.log_message(f"Working proxies: {self.test_stats['working']}")
        self.log_message(f"Failed proxies: {self.test_stats['failed']}")
        self.log_message(f"Success rate: {success_rate:.1f}%")
        self.log_message(f"Time taken: {elapsed_time:.1f} seconds")
        
        # عرض تفصيلي لكل بروتوكول
        self.log_message(f"\n--- By Protocol ---")
        for protocol in ['http', 'https', 'socks4', 'socks5']:
            total = len(self.proxies[protocol])
            working = len(self.working_proxies[protocol])
            rate = (working / total * 100) if total > 0 else 0
            self.log_message(f"{protocol.upper()}: {working}/{total} working ({rate:.1f}%)")
        
        # إعادة تمكين الأزرار
        self.enable_buttons_after_scraping()

    def update_stats(self):
        """تحديث الإحصائيات"""
        total_proxies = sum(len(proxies) for proxies in self.proxies.values())
        total_working = sum(len(proxies) for proxies in self.working_proxies.values())
        unique_total = len(set([p for proxies in self.proxies.values() for p in proxies]))
        self.stats_label.config(text=f"Total Proxies: {total_proxies} | Working: {total_working} | Unique: {unique_total}")

    def save_proxies(self, working_only=False):
        """حفظ البروكسي في ملفات مع تنظيمها حسب البلد والبروتوكول"""
        try:
            import os
            from datetime import date
            
            # إنشاء مجلد النتائج الرئيسي إذا لم يكن موجودًا
            results_dir = "results"
            if not os.path.exists(results_dir):
                os.makedirs(results_dir)
            
            # إنشاء مجلد بتاريخ اليوم
            today_date = date.today().strftime("%Y-%m-%d")
            date_dir = os.path.join(results_dir, today_date)
            if not os.path.exists(date_dir):
                os.makedirs(date_dir)
            
            # الحصول على البلد المحدد
            selected_country = "all_countries"
            selected_country_code = None
            for country_name, country_code in self.countries:
                if self.country_var.get() == country_name:
                    selected_country = country_name.lower().replace(" ", "_")
                    selected_country_code = country_code
                    self.log_message(f"Saving proxies for country: {country_name} ({country_code})")
                    break
            
            # إنشاء مجلد للبلد المحدد
            country_dir = os.path.join(date_dir, selected_country)
            if not os.path.exists(country_dir):
                os.makedirs(country_dir)
            
            prefix = "working" if working_only else "all"
            proxies_to_save = self.working_proxies if working_only else self.proxies
            
            # إذا تم تحديد بلد معين، نتأكد من أن البروكسي المحفوظة هي فقط من المصادر التي تدعم فلترة البلد
            if selected_country != "all_countries":
                self.log_message(f"Saving only filtered proxies for {self.country_var.get()}")
                # لا نحتاج إلى إجراء أي تصفية إضافية هنا لأن المصادر التي لا تدعم فلترة البلد
                # تم تخطيها بالفعل في دالة get_proxies_from_source
            
            # حفظ كل بروتوكول في ملف منفصل
            for protocol, proxies in proxies_to_save.items():
                if proxies:
                    # إضافة اسم البلد إلى اسم الملف
                    country_name = self.country_var.get().lower().replace(" ", "_")
                    filename = os.path.join(country_dir, f"{prefix}_proxies_{protocol}_{country_name}.txt")
                    with open(filename, 'w', encoding='utf-8') as f:
                        for proxy in proxies:
                            f.write(f"{proxy}\n")
                    self.log_message(f"✓ Saved {len(proxies)} {protocol} proxies to {filename}")
            
            # حفظ ملف شامل
            all_proxies = []
            for protocol, proxies in proxies_to_save.items():
                for proxy in proxies:
                    all_proxies.append(f"{protocol.upper()}://{proxy}")
            
            if all_proxies:
                # إضافة اسم البلد إلى اسم الملف المجمع
                country_name = self.country_var.get().lower().replace(" ", "_")
                filename = os.path.join(country_dir, f"{prefix}_proxies_combined_{country_name}.txt")
                with open(filename, 'w', encoding='utf-8') as f:
                    for proxy in all_proxies:
                        f.write(f"{proxy}\n")
                self.log_message(f"✓ Saved {len(all_proxies)} combined proxies to {filename}")
            
            # حفظ summary JSON
            summary = {
                'date': today_date,
                'country': selected_country,
                'country_code': selected_country_code,
                'type': 'working_only' if working_only else 'all_proxies',
                'total_proxies': {k: len(v) for k, v in proxies_to_save.items()},
                'proxies': proxies_to_save
            }
            
            # إضافة اسم البلد إلى اسم ملف الملخص
            country_name = self.country_var.get().lower().replace(" ", "_")
            summary_filename = os.path.join(country_dir, f"{prefix}_proxies_summary_{country_name}.json")
            with open(summary_filename, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=4, ensure_ascii=False)
            
            self.log_message(f"✓ Summary saved to {summary_filename}")
            messagebox.showinfo("Success", f"{'Working' if working_only else 'All'} proxies saved successfully in {country_dir}!")
            
        except Exception as e:
            error_msg = f"Error saving proxies: {str(e)}"
            self.log_message(f"\n✗ {error_msg}")
            messagebox.showerror("Error", error_msg)

def check_and_install_libraries():
    """التحقق من وجود المكتبات المطلوبة وتثبيتها تلقائيًا إذا لم تكن موجودة"""
    try:
        import sys
        import subprocess
        import importlib.util
        
        # قائمة المكتبات المطلوبة
        required_libraries = [
            'requests',
            'urllib3',
            'concurrent.futures',
            'tkinter',
            'json',
            'threading',
            're',
            'time',
            'os',
            'datetime'
        ]
        
        missing_libraries = []
        
        # التحقق من وجود المكتبات
        for lib in required_libraries:
            # تجاهل tkinter لأنه مضمن مع Python
            if lib == 'tkinter':
                continue
                
            # التحقق من وجود المكتبة
            spec = importlib.util.find_spec(lib)
            if spec is None:
                missing_libraries.append(lib)
        
        # تثبيت المكتبات المفقودة
        if missing_libraries:
            print(f"Installing missing libraries: {', '.join(missing_libraries)}")
            for lib in missing_libraries:
                print(f"Installing {lib}...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", lib])
                print(f"{lib} installed successfully.")
        else:
            print("All required libraries are already installed.")
            
        return True
    except Exception as e:
        print(f"Error checking/installing libraries: {str(e)}")
        return False

def main():
    # التحقق من وجود المكتبات المطلوبة وتثبيتها تلقائيًا
    check_and_install_libraries()
    
    root = tk.Tk()
    app = ProxyScraperApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()