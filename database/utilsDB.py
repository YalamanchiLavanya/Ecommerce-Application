from database.connection import DatabaseConnection
from hmac import compare_digest 
#hmac module is to generate and verify keyed-hash
#message authentication codes..

#after adding checkoutkey column in orders table
from decimal  import Decimal
from mysql.connector import IntegrityError,errorcode

class AuthQueries:
    @staticmethod
    def insertUserRecord(name,email,phone,password_hash):
        with DatabaseConnection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO USERS(USERNAME,EMAIL,
                    PHONE,HASHPASSWORD,ROLE,IS_VERIFIED)
                    VALUES(%s,%s,%s,%s,"USER",FALSE)
                    """,(name,email,phone,password_hash),                    
                )
                user_id = cursor.lastrowid
            connection.commit()
            return user_id
    @staticmethod
    def getUserData(email):
        with DatabaseConnection() as connection:
            with connection.cursor(dictionary=True,
                                   buffered=True) as cursor:
                cursor.execute(
                    """SELECT USERID AS userid,
                    USERNAME as username,EMAIL as email,
                    HASHPASSWORD AS hashpassword,
                    ROLE AS role,
                    IS_ACTIVE AS is_active,
                    IS_VERIFIED AS is_verified
                    FROM USERS
                    WHERE EMAIL = %s""",(email,),
                )
                return cursor.fetchone()
    @staticmethod
    def saveVerificationCode(user_id,code_hash):
        with DatabaseConnection() as connection:
            #This query generates and stores a new otp for user
            #while preventing them from requesting new codes
            #too quickly
            with connection.cursor() as cursor:
                cursor.execute(
                    """UPDATE USERS SET OTP_HASH=%s,
                    OTP_EXPIRES_AT=UTC_TIMESTAMP() + 
                    INTERVAL 10 MINUTE,
                    OTP_ATTEMPTS=0 WHERE USERID=%s
                    AND ROLE ='USER' AND IS_ACTIVE=TRUE
                    AND IS_VERIFIED=FALSE
                    AND (OTP_EXPIRES_AT IS NULL
                    OR OTP_EXPIRES_AT <= UTC_TIMESTAMP() +
                    INTERVAL 9 MINUTE)""",(code_hash,user_id),)
                saved = cursor.rowcount == 1
                connection.commit()
                return saved
    @staticmethod
    #Email OTP Verification after Registration
    #Finds an Eligble user
    #Locks the user row during the verification
    #Compares the hashes
    #Saves the result
    def verifyCode(user_id,code_hash):
        with DatabaseConnection() as connection:
            with connection.cursor(dictionary=True) as cursor:
                cursor.execute(
                    """SELECT OTP_HASH AS otp_hash FROM USERS
                    WHERE USERID = %s AND ROLE = 'USER'
                    AND IS_ACTIVE = TRUE
                    AND IS_VERIFIED = FALSE
                    AND OTP_EXPIRES_AT> UTC_TIMESTAMP()
                    AND OTP_ATTEMPTS < 5 FOR UPDATE
                    """,(user_id,),
                    )
                pending_user = cursor.fetchone()
                if pending_user is None:
                    return False
                verified = compare_digest(pending_user['otp_hash'],
                                              code_hash)
                if verified:
                    cursor.execute(
                        """UPDATE USERS SET IS_VERIFIED = TRUE,
                        OTP_HASH=NULL,
                        OTP_EXPIRES_AT=NULL,
                        OTP_ATTEMPTS=0
                        WHERE USERID = %s""",(user_id,),
                        )
                else:
                    cursor.execute(
                        """UPDATE USERS SET OTP_ATTEMPTS=
                        OTP_ATTEMPTS+1
                        WHERE USERID = %s""",(user_id,),
                        )
            connection.commit()
            return verified


# Fetch active products
def get_active_products(category="", search=""):

    query = """
        SELECT
            PRODUCTID AS product_id,
            PRODUCTNAME AS name,
            DESCRIPTION AS description,
            CATEGORY AS category_name,
            QUANTITY AS stock,
            BUYPRICE AS buy_price,
            SALEPRICE AS price,
            IMGNAME AS image,
            STOREDPATH AS stored_path,
            IS_ACTIVE AS is_active
        FROM PRODUCTS
        WHERE IS_ACTIVE = 1
    """

    params = []

    # Filter products by category
    if category:
        query += " AND TRIM(CATEGORY) = %s"
        params.append(category)

    # Search products by name
    if search:
        query += " AND LOWER(PRODUCTNAME) LIKE LOWER(%s)"
        params.append(f"%{search}%")

    query += " ORDER BY PRODUCTID DESC"

    with DatabaseConnection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(query, tuple(params))
            return cursor.fetchall()


# Fetch a single product by ID
def get_product_by_id(product_id):

    with DatabaseConnection() as connection:
        with connection.cursor(dictionary=True) as cursor:

            cursor.execute(
                """
                SELECT
            PRODUCTID AS id,
            PRODUCTNAME AS name,
            DESCRIPTION AS description,
            CATEGORY AS category,
            QUANTITY AS stock,
            BUYPRICE AS buyprice,
            SALEPRICE AS price,
            IMGNAME AS imgname,
            STOREDPATH AS image_path,
            IS_ACTIVE AS is_active
        FROM products
        WHERE PRODUCTID = %s
                """,
                (product_id,)
            )

            return cursor.fetchone()


# Fetch unique categories from PRODUCTS table
def get_product_categories():
    with DatabaseConnection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT DISTINCT
                    CATEGORY AS category
                FROM PRODUCTS
                WHERE CATEGORY IS NOT NULL
                  AND TRIM(CATEGORY) != ''
                ORDER BY CATEGORY
            """)

            return cursor.fetchall()

#create functions for proceeding orders
def create_pending_order(user_id,cart,checkout_key):
    """Pending Orders"""
    with DatabaseConnection() as connection:
        connection.start_transaction()
        try:
            with connection.cursor(dictionary = True,
                                   buffered=True) as cursor:
                try:
                   cursor.execute("""
                        INSERT INTO ORDERS (USERID, STATUS, CHECKOUT_KEY)
                        VALUES (%s, 'PENDING', %s)
                    """, (user_id, checkout_key))
                except IntegrityError as error:
                    if error.errno != errorcode.ER_DUP_ENTRY:
                        raise
                    connection.rollback()
                    cursor.execute(
                        """SELECT ORDERID FROM ORDERS
                        WHERE CHECKOUT_KEY = %s AND USERID = %s;
                        """,
                        (checkout_key,user_id)
                    )    
                    existing_order = cursor.fetchone()
                    if existing_order is None:
                        raise
                    return existing_order["ORDERID"]

                order_id = cursor.lastrowid
                for product_key,quantity in cart.items():
                    product_id = int(product_key)
                    cursor.execute(
                                    """
                                    SELECT
                                        PRODUCTNAME AS productName,
                                        SALEPRICE AS salePrice,
                                        QUANTITY AS stock
                                    FROM PRODUCTS
                                    WHERE PRODUCTID = %s
                                    AND IS_ACTIVE = TRUE
                                    """,
                                    (product_id,)
                                )
                    product = cursor.fetchone()
                    if product is None or product['salePrice'] is None:
                        raise ValueError("A product in your cart is Unavaialable")
                    if not 1 <= quantity <= (product["stock"] or 0):
                        raise ValueError(
                            f"Check the available stock for {product["productName"]}"
                        )
                    price = Decimal(str(product["salePrice"])).quantize(
                        Decimal("0.01")
                    )
                    if price <= 0:
                        raise ValueError(
                            f"Check the price for {product['PRODUCTNAME']}"
                        )
                    cursor.execute(
                        """INSERT INTO ORDER_DETAILS
                        (ORDERID,PRODUCTID,QUANTITY,PRICE)
                        VALUES(%s,%s,%s,%s)""",
                        (order_id,product_id,quantity,price),
                    )
                connection.commit()
                return order_id
        except Exception:
            connection.rollback()
            raise       

#Get customer orders


# Customer single order details
def get_customer_order(order_id, user_id):

    with DatabaseConnection() as connection:
        with connection.cursor(
            dictionary=True,
            buffered=True
        ) as cursor:

            cursor.execute(
                """
                SELECT
                    o.ORDERID AS id,
                    o.STATUS AS status,
                    o.RAZORPAY_PAYMENT_ID AS payment_id,
                    COALESCE(SUM(d.SUBTOTAL), 0) AS total
                FROM ORDERS AS o
                LEFT JOIN ORDER_DETAILS AS d
                    ON d.ORDERID = o.ORDERID
                WHERE o.ORDERID = %s
                  AND o.USERID = %s
                GROUP BY
                    o.ORDERID,
                    o.STATUS,
                    o.RAZORPAY_PAYMENT_ID
                """,
                (order_id, user_id)
            )

            return cursor.fetchone()


# Customer order history
def get_customer_orders(user_id):

    with DatabaseConnection() as connection:
        with connection.cursor(
            dictionary=True,
            buffered=True
        ) as cursor:

            cursor.execute(
                """
                SELECT
                    o.ORDERID AS id,
                    o.STATUS AS status,
                    o.CREATED_AT AS created_at,
                    o.RAZORPAY_PAYMENT_ID AS payment_id,

                    COALESCE(
                        o.PAYMENT_AMOUNT_PAISE / 100,
                        SUM(d.SUBTOTAL),
                        0
                    ) AS total,

                    COUNT(d.ORDERID) AS item_count

                FROM ORDERS AS o

                LEFT JOIN ORDER_DETAILS AS d
                    ON d.ORDERID = o.ORDERID

                WHERE o.USERID = %s

                GROUP BY
                    o.ORDERID,
                    o.STATUS,
                    o.CREATED_AT,
                    o.RAZORPAY_PAYMENT_ID,
                    o.PAYMENT_AMOUNT_PAISE

                ORDER BY o.ORDERID DESC
                """,
                (user_id,)
            )

            return cursor.fetchall()


# Invoice related
def get_order_invoice_items(order_id, user_id):

    with DatabaseConnection() as connection:
        with connection.cursor(
            dictionary=True
        ) as cursor:

            cursor.execute(
                """
                SELECT
                    p.PRODUCTNAME AS name,
                    d.QUANTITY AS quantity,
                    d.PRICE AS price,
                    d.SUBTOTAL AS subtotal

                FROM ORDER_DETAILS AS d

                JOIN PRODUCTS AS p
                    ON p.PRODUCTID = d.PRODUCTID

                JOIN ORDERS AS o
                    ON o.ORDERID = d.ORDERID

                WHERE o.ORDERID = %s
                  AND o.USERID = %s
                  AND o.RAZORPAY_PAYMENT_ID IS NOT NULL
                """,
                (order_id, user_id)
            )

            return cursor.fetchall()
