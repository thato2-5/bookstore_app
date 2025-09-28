# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home01.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home03.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home04.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home05.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home06.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home07.png)

# Screenshot
![alt text](https://github.com/thato2-5/bookstore_app/blob/main/home08.png)

# 1. System Architecture Diagram
``` mermaid
graph TB
    A[Client Browser] --> B[Flask Web Server]
    B --> C[Authentication Module]
    B --> D[Book Catalog Module]
    B --> E[Shopping Cart Module]
    B --> F[Order Management Module]
    B --> G[PDF Generation Module]
    B --> H[QR Code Generator]
    
    C --> I[User Database]
    D --> J[Book Database]
    E --> K[Cart Database]
    F --> L[Order Database]
    G --> M[PDF Files]
    H --> N[QR Code Images]
    
    subgraph "Backend Services"
        O[ReportLab] --> G
        P[QRCode Library] --> H
        Q[SQLAlchemy] --> I
        Q --> J
        Q --> K
        Q --> L
    end
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
    style E fill:#fce4ec
    style F fill:#e0f2f1
    style G fill:#fff8e1
    style H fill:#f1f8e9
```

# 2. Database Schema Diagram
``` mermaid
erDiagram
    USER {
        int id PK
        string username UK
        string email UK
        string password_hash
        boolean is_admin
        datetime created_at
    }
    
    BOOK {
        int id PK
        string title
        string author
        string isbn UK
        float price
        int stock
        text description
        string image_url
        datetime created_at
    }
    
    CART_ITEM {
        int id PK
        int user_id FK
        int book_id FK
        int quantity
        datetime added_at
    }
    
    ORDER {
        int id PK
        string order_number UK
        int user_id FK
        float total_amount
        string status
        datetime created_at
    }
    
    ORDER_ITEM {
        int id PK
        int order_id FK
        int book_id FK
        int quantity
        float price
    }
    
    QUOTE {
        int id PK
        string quote_number UK
        int user_id FK
        float total_amount
        datetime valid_until
        datetime created_at
    }
    
    QUOTE_ITEM {
        int id PK
        int quote_id FK
        int book_id FK
        int quantity
        float price
    }
    
    USER ||--o{ CART_ITEM : has
    USER ||--o{ ORDER : places
    USER ||--o{ QUOTE : generates
    BOOK ||--o{ CART_ITEM : included_in
    BOOK ||--o{ ORDER_ITEM : ordered_in
    BOOK ||--o{ QUOTE_ITEM : quoted_in
    ORDER ||--o{ ORDER_ITEM : contains
    QUOTE ||--o{ QUOTE_ITEM : contains
```

# 3. User Authentication Flowchart
``` mermaid
flowchart TD
    A[Start] --> B[Access Application]
    B --> C{User Authenticated?}
    
    C -->|No| D[Show Login/Register]
    C -->|Yes| E[Show Dashboard]
    
    D --> F{User Action}
    F -->|Login| G[Enter Credentials]
    F -->|Register| H[Create New Account]
    
    G --> I{Valid Credentials?}
    I -->|No| J[Show Error Message]
    I -->|Yes| K[Create Session]
    
    H --> L{Registration Valid?}
    L -->|No| M[Show Error Message]
    L -->|Yes| N[Create User Account]
    N --> K
    
    J --> D
    M --> D
    
    K --> E
    E --> O[Access Protected Features]
    O --> P[Logout]
    P --> B
```

# 4. Shopping Cart & Checkout Process
``` mermaid
sequenceDiagram
    participant U as User
    participant C as Cart System
    participant B as Book Inventory
    participant O as Order System
    participant P as PDF Generator
    participant Q as QR Generator
    
    U->>C: Add Book to Cart
    C->>B: Check Stock Availability
    B-->>C: Stock Status
    C-->>U: Cart Updated
    
    U->>C: View Cart
    C-->>U: Display Cart Items
    
    U->>C: Update Quantities
    C->>B: Validate Stock
    B-->>C: Validation Result
    C-->>U: Cart Updated
    
    U->>O: Initiate Checkout
    O->>B: Reserve Items
    O->>O: Create Order Record
    O->>P: Generate Invoice PDF
    P->>Q: Create QR Code
    Q-->>P: QR Code Image
    P-->>O: PDF Invoice
    O-->>U: Order Confirmation
    
    U->>O: Download Invoice
    O-->>U: PDF File
```

# 5. PDF Generation Workflow
``` mermaid
flowchart LR
    A[Document Request] --> B{Document Type}
    
    B -->|Invoice| C[Fetch Order Data]
    B -->|Quote| D[Fetch Quote Data]
    
    C --> E[Prepare Document Data]
    D --> E
    
    E --> F[Generate PDF Canvas]
    F --> G[Add Header Information]
    G --> H[Add Customer Details]
    H --> I[Add Itemized List]
    I --> J[Calculate Totals]
    J --> K[Generate QR Code]
    K --> L[Embed QR in PDF]
    L --> M[Finalize PDF]
    M --> N[Return PDF File]
    N --> O[User Download]
```

# 6. Component Relationship Diagram
``` mermaid
graph TB
    subgraph "Presentation Layer"
        A[Templates]
        B[Static Files]
        C[Forms]
    end
    
    subgraph "Business Logic Layer"
        D[Authentication Controller]
        E[Book Controller]
        F[Cart Controller]
        G[Order Controller]
        H[Quote Controller]
        I[PDF Service]
        J[QR Code Service]
    end
    
    subgraph "Data Access Layer"
        K[User Model]
        L[Book Model]
        M[Cart Model]
        N[Order Model]
        O[Quote Model]
    end
    
    subgraph "Database Layer"
        P[SQLite Database]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    D --> K
    E --> L
    F --> M
    G --> N
    H --> O
    
    K --> P
    L --> P
    M --> P
    N --> P
    O --> P
    
    G --> I
    H --> I
    I --> J
    
    style A fill:#e3f2fd
    style B fill:#e3f2fd
    style C fill:#e3f2fd
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#f3e5f5
    style G fill:#f3e5f5
    style H fill:#f3e5f5
    style I fill:#fff3e0
    style J fill:#fff3e0
    style K fill:#e8f5e8
    style L fill:#e8f5e8
    style M fill:#e8f5e8
    style N fill:#e8f5e8
    style O fill:#e8f5e8
    style P fill:#ffebee
```

# 7. Admin Management Flow
``` mermaid
flowchart TD
    A[Admin Login] --> B[Admin Dashboard]
    B --> C{Admin Action}
    
    C -->|Manage Books| D
    C -->|View Orders| E
    C -->|Update System| F
    
    subgraph D[Book Management]
        D1[Add New Book]
        D2[Update Stock]
        D3[Edit Book Details]
        D4[View All Books]
    end
    
    subgraph E[Order Management]
        E1[View Recent Orders]
        E2[Order Statistics]
        E3[Update Order Status]
    end
    
    subgraph F[System Management]
        F1[User Management]
        F2[System Settings]
        F3[Backup Database]
    end
    
    D --> G[Update Database]
    E --> H[Generate Reports]
    F --> I[System Updated]
    
    G --> B
    H --> B
    I --> B
```

# 8. API Endpoint Map
``` mermaid
graph LR
    A[Web Browser] --> B[Flask Routes]
    
    subgraph B["Application Routes"]
        C[GET / - Home]
        D[GET/POST /login - Authentication]
        E[GET/POST /register - Registration]
        F[GET /books - Book Catalog]
        G[POST /add_to_cart - Cart Management]
        H[GET /cart - View Cart]
        I[POST /update_cart - Modify Cart]
        J[GET/POST /checkout - Checkout]
        K[POST /generate_quote - Quote Generation]
        L[GET /orders - Order History]
        M[GET /quotes - Quote History]
        N[GET /order/&lt;id&gt;/invoice - PDF Invoice]
        O[GET /quote/&lt;id&gt;/pdf - PDF Quote]
        P[GET /admin - Admin Panel]
        Q[POST /admin/add_book - Add Book]
        R[POST /admin/update_stock - Stock Management]
    end
    
    B --> S[Database]
    B --> T[PDF Generator]
    B --> U[QR Code Generator]
    
    style C fill:#bbdefb
    style D fill:#c8e6c9
    style E fill:#c8e6c9
    style F fill:#fff9c4
    style G fill:#ffccbc
    style H fill:#ffccbc
    style I fill:#ffccbc
    style J fill:#d1c4e9
    style K fill:#d1c4e9
    style L fill:#b2ebf2
    style M fill:#b2ebf2
    style N fill:#f8bbd9
    style O fill:#f8bbd9
    style P fill:#ffcdd2
    style Q fill:#ffcdd2
    style R fill:#ffcdd2
```

# 9. Security Implementation Diagram
``` mermaid
graph TB
    A[User Request] --> B[Authentication Middleware]
    B --> C{Valid Session?}
    
    C -->|No| D[Redirect to Login]
    C -->|Yes| E[Check Permissions]
    
    E --> F{User Role}
    F -->|Admin| G[Full System Access]
    F -->|Regular User| H[Limited Access]
    
    G --> I[Admin Features]
    H --> J[User Features]
    
    subgraph I[Admin Privileges]
        I1[Manage Books]
        I2[View All Orders]
        I3[System Administration]
    end
    
    subgraph J[User Privileges]
        J1[Browse Books]
        J2[Shopping Cart]
        J3[Personal Orders]
        J4[Quote Generation]
    end
    
    D --> K[Login Form]
    K --> L[Credential Validation]
    L --> M{Valid Credentials?}
    M -->|Yes| N[Create Session]
    M -->|No| O[Show Error]
    N --> E
    O --> K
```

# 10. Data Flow Diagram
``` mermaid
flowchart TD
    A[User Interface] --> B[HTTP Requests]
    B --> C[Flask Application]
    
    subgraph C["Application Processing"]
        D[Request Parsing]
        E[Authentication Check]
        F[Business Logic]
        G[Data Validation]
        H[Response Generation]
    end
    
    C --> I[(SQLite Database)]
    
    subgraph J["External Services"]
        K[PDF Generation]
        L[QR Code Creation]
    end
    
    F --> K
    F --> L
    
    K --> M[PDF Documents]
    L --> N[QR Code Images]
    
    H --> O[HTTP Responses]
    O --> P[User Interface]
    
    style A fill:#e1f5fe
    style P fill:#e1f5fe
    style C fill:#f3e5f5
    style I fill:#e8f5e8
    style J fill:#fff3e0
```
