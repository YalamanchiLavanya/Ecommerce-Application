- MySQL dump 10.13  Distrib 26.7.0, for macos15 (arm64)
--
-- Host: localhost    Database: ecommerce
-- ------------------------------------------------------
-- Server version	26.7.0

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `CART`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `CART` (
  `CARTID` bigint NOT NULL AUTO_INCREMENT,
  `USERID` bigint DEFAULT NULL,
  `PRODUCTID` bigint DEFAULT NULL,
  `QUANTITY` int DEFAULT '1',
  PRIMARY KEY (`CARTID`),
  KEY `USERID` (`USERID`),
  KEY `PRODUCTID` (`PRODUCTID`),
  CONSTRAINT `cart_ibfk_1` FOREIGN KEY (`USERID`) REFERENCES `USERS` (`USERID`),
  CONSTRAINT `cart_ibfk_2` FOREIGN KEY (`PRODUCTID`) REFERENCES `PRODUCTS` (`PRODUCTID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `CATEGORIES`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `CATEGORIES` (
  `NAME` varchar(50) NOT NULL,
  PRIMARY KEY (`NAME`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `ORDER_DETAILS`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ORDER_DETAILS` (
  `ORDERID` bigint DEFAULT NULL,
  `PRODUCTID` bigint DEFAULT NULL,
  `QUANTITY` int unsigned DEFAULT '1',
  `PRICE` decimal(15,2) DEFAULT '0.00',
  `SUBTOTAL` decimal(25,2) GENERATED ALWAYS AS ((`QUANTITY` * `PRICE`)) STORED,
  KEY `ORDERID` (`ORDERID`),
  KEY `PRODUCTID` (`PRODUCTID`),
  CONSTRAINT `order_details_ibfk_1` FOREIGN KEY (`ORDERID`) REFERENCES `ORDERS` (`ORDERID`),
  CONSTRAINT `order_details_ibfk_2` FOREIGN KEY (`PRODUCTID`) REFERENCES `PRODUCTS` (`PRODUCTID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `ORDERS`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `ORDERS` (
  `ORDERID` bigint NOT NULL AUTO_INCREMENT,
  `USERID` bigint DEFAULT NULL,
  `STATUS` enum('SHIPPED','DELIVERED','CANCELLED','PENDING','PLACED') DEFAULT 'PENDING',
  `ADDRESS` varchar(255) DEFAULT NULL,
  `CREATED_AT` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `CHECKOUT_KEY` char(64) DEFAULT NULL,
  `RAZORPAY_ORDER_ID` varchar(64) DEFAULT NULL,
  `RAZORPAY_PAYMENT_ID` varchar(64) DEFAULT NULL,
  `PAYMENT_AMOUNT_PAISE` bigint unsigned DEFAULT NULL,
  PRIMARY KEY (`ORDERID`),
  UNIQUE KEY `CHECKOUT_KEY` (`CHECKOUT_KEY`),
  UNIQUE KEY `RAZORPAY_ORDER_ID` (`RAZORPAY_ORDER_ID`),
  UNIQUE KEY `RAZORPAY_PAYMENT_ID` (`RAZORPAY_PAYMENT_ID`),
  KEY `USERID` (`USERID`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`USERID`) REFERENCES `USERS` (`USERID`)
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `PAYMENTS`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `PAYMENTS` (
  `PAYMENTID` bigint NOT NULL AUTO_INCREMENT,
  `USERID` bigint DEFAULT NULL,
  `ORDERID` bigint DEFAULT NULL,
  `METHOD` enum('CASH','UPI','NETBANKING') DEFAULT NULL,
  `AMOUNT` float(20,2) DEFAULT '0.00',
  `CREATED_AT` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`PAYMENTID`),
  KEY `USERID` (`USERID`),
  KEY `ORDERID` (`ORDERID`),
  CONSTRAINT `payments_ibfk_1` FOREIGN KEY (`USERID`) REFERENCES `USERS` (`USERID`),
  CONSTRAINT `payments_ibfk_2` FOREIGN KEY (`ORDERID`) REFERENCES `ORDERS` (`ORDERID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `PRODUCTS`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `PRODUCTS` (
  `PRODUCTID` bigint NOT NULL AUTO_INCREMENT,
  `PRODUCTNAME` varchar(100) NOT NULL,
  `DESCRIPTION` text,
  `CATEGORY` varchar(50) DEFAULT NULL,
  `QUANTITY` int unsigned DEFAULT '0',
  `BUYPRICE` float(15,2) DEFAULT '0.00',
  `SALEPRICE` decimal(15,2) DEFAULT '0.00',
  `IMGNAME` varchar(100) DEFAULT NULL,
  `STOREDPATH` varchar(255) DEFAULT NULL,
  `IS_ACTIVE` tinyint(1) DEFAULT '1',
  `CREATED_AT` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `UPDATED_AT` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`PRODUCTID`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `USERS`
--

/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `USERS` (
  `USERID` bigint NOT NULL AUTO_INCREMENT,
  `USERNAME` varchar(50) NOT NULL,
  `EMAIL` varchar(50) NOT NULL,
  `HASHPASSWORD` varchar(255) NOT NULL,
  `ROLE` enum('ADMIN','USER') DEFAULT 'USER',
  `GENDER` enum('MALE','FEMALE') DEFAULT NULL,
  `PHONE` varchar(20) DEFAULT NULL,
  `DATEOFBIRTH` date DEFAULT NULL,
  `PROFILENAME` varchar(255) DEFAULT NULL,
  `PROFILEPATH` varchar(255) DEFAULT NULL,
  `IS_ACTIVE` tinyint(1) DEFAULT '1',
  `CREATED_AT` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `UPDATED_AT` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `IS_VERIFIED` tinyint(1) NOT NULL DEFAULT '0',
  `OTP_HASH` char(64) DEFAULT NULL,
  `OTP_EXPIRES_AT` datetime DEFAULT NULL,
  `OTP_ATTEMPTS` tinyint unsigned NOT NULL DEFAULT '0',
  PRIMARY KEY (`USERID`),
  UNIQUE KEY `EMAIL` (`EMAIL`)
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-16  0:13:12