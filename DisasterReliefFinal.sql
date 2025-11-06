CREATE DATABASE  IF NOT EXISTS `disaster_relief` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `disaster_relief`;
-- MySQL dump 10.13  Distrib 8.0.43, for Win64 (x86_64)
--
-- Host: localhost    Database: disaster_relief
-- ------------------------------------------------------
-- Server version	8.0.43

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `admin_alerts`
--

DROP TABLE IF EXISTS `admin_alerts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admin_alerts` (
  `AlertID` int NOT NULL AUTO_INCREMENT,
  `Message` varchar(255) DEFAULT NULL,
  `CreatedAt` datetime DEFAULT NULL,
  PRIMARY KEY (`AlertID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admin_alerts`
--

LOCK TABLES `admin_alerts` WRITE;
/*!40000 ALTER TABLE `admin_alerts` DISABLE KEYS */;
/*!40000 ALTER TABLE `admin_alerts` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `admins`
--

DROP TABLE IF EXISTS `admins`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `admins` (
  `AdminID` int NOT NULL AUTO_INCREMENT,
  `Username` varchar(100) DEFAULT NULL,
  `Password` varchar(255) DEFAULT NULL,
  `CreatedAt` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`AdminID`),
  UNIQUE KEY `Username` (`Username`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `admins`
--

LOCK TABLES `admins` WRITE;
/*!40000 ALTER TABLE `admins` DISABLE KEYS */;
INSERT INTO `admins` VALUES (1,'harsha','1234','2025-10-30 16:15:15'),(2,'havy','9876','2025-11-04 13:29:24'),(3,'harini','1234','2025-11-04 16:20:35'),(4,'arpita','9876','2025-11-05 19:42:37');
/*!40000 ALTER TABLE `admins` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `donation`
--

DROP TABLE IF EXISTS `donation`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donation` (
  `DonationID` int unsigned NOT NULL AUTO_INCREMENT,
  `DonorID` int unsigned DEFAULT NULL,
  `Amount` decimal(12,2) DEFAULT '0.00',
  `DonationType` enum('cash','goods','services') DEFAULT 'cash',
  `Description` text,
  `DonationDate` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `AllocatedCampID` int unsigned DEFAULT NULL,
  PRIMARY KEY (`DonationID`),
  KEY `fk_donation_camp` (`AllocatedCampID`),
  KEY `idx_donation_donor` (`DonorID`),
  CONSTRAINT `fk_donation_camp` FOREIGN KEY (`AllocatedCampID`) REFERENCES `relief_camp` (`CampID`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_donation_donor` FOREIGN KEY (`DonorID`) REFERENCES `donor` (`DonorID`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `donation_chk_1` CHECK ((`Amount` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donation`
--

LOCK TABLES `donation` WRITE;
/*!40000 ALTER TABLE `donation` DISABLE KEYS */;
INSERT INTO `donation` VALUES (1,1,5000.00,'cash','Emergency fund for camp supplies','2025-10-05 01:44:16',1),(2,NULL,300.00,'goods','Rice and grains','2025-10-05 01:44:16',2),(3,3,200.00,'goods','Blankets','2025-10-05 01:44:16',3),(4,4,1000.00,'cash','Medicines purchase','2025-10-05 01:44:16',4),(5,5,50.00,'goods','First Aid Kits','2025-10-05 01:44:16',5),(6,6,1500.00,'cash','Fuel for transport','2025-10-05 01:44:16',6),(7,7,20.00,'goods','Masks','2025-10-05 01:44:16',7),(8,8,100.00,'goods','Sanitizers','2025-10-05 01:44:16',8),(9,9,700.00,'cash','Camp maintenance','2025-10-05 01:44:16',9),(10,10,30.00,'goods','Clothes','2025-10-05 01:44:16',10),(11,11,500.00,'cash','Cooking Gas supply','2025-10-05 01:44:16',11),(12,12,100.00,'goods','Soap Bars','2025-10-05 01:44:16',12),(13,13,80.00,'goods','Batteries','2025-10-05 01:44:16',13),(14,14,2000.00,'cash','Water Purifiers','2025-10-05 01:44:16',14),(15,15,10.00,'goods','Stretcher','2025-10-05 01:44:16',15),(16,16,150.00,'goods','Lanterns','2025-10-05 01:44:16',16),(17,17,100.00,'goods','Sleeping Bags','2025-10-05 01:44:16',17),(18,18,50.00,'goods','Gloves','2025-10-05 01:44:16',18),(19,19,300.00,'goods','Medical Masks','2025-10-05 01:44:16',19),(20,20,100.00,'goods','Hand Sanitizers','2025-10-05 01:44:16',20),(21,1,0.00,'goods','Blankets','2025-10-13 04:57:21',1),(23,1,5000.00,'cash','Relief fund','2025-10-13 12:00:19',2),(24,NULL,2500.00,'cash','Cyclone Relief Fund','2025-10-13 15:36:19',3),(25,12,123.00,'cash',NULL,'2025-10-24 12:06:17',2),(26,1,100.00,'cash','GUI trigger test','2025-11-04 18:46:19',NULL),(27,1,100.00,'cash','GUI trigger test','2025-11-04 18:46:28',NULL),(28,1,250.00,'cash','Trigger test donation','2025-11-04 23:18:01',NULL),(29,1,100.00,'cash','GUI trigger test','2025-11-04 23:19:15',NULL),(30,21,2345.00,'cash','hello','2025-11-04 23:21:48',2),(31,1,250.00,'cash','Trigger test donation','2025-11-05 08:41:00',NULL),(32,1,100.00,'cash','GUI trigger test','2025-11-05 08:42:16',NULL),(35,1,123.00,'cash','chocolates','2025-11-06 09:32:36',2),(36,22,342.00,'cash','Trial','2025-11-06 12:47:54',2);
/*!40000 ALTER TABLE `donation` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_donation_to_supply` AFTER INSERT ON `donation` FOR EACH ROW BEGIN
  IF NEW.DonationType = 'goods' THEN
    INSERT INTO supply (ItemName, Quantity, Unit, CampID)
    VALUES (NEW.Description, 10, 'units', NEW.AllocatedCampID);
  END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_update_total_donations` AFTER INSERT ON `donation` FOR EACH ROW BEGIN
  UPDATE donor
  SET Total_Donations = IFNULL(Total_Donations, 0) + NEW.Amount
  WHERE DonorID = NEW.DonorID;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `donor`
--

DROP TABLE IF EXISTS `donor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donor` (
  `DonorID` int unsigned NOT NULL AUTO_INCREMENT,
  `DonorName` varchar(150) NOT NULL,
  `Contact` varchar(100) DEFAULT NULL,
  `Email` varchar(150) DEFAULT NULL,
  `Address` text,
  `RegisteredAt` datetime DEFAULT CURRENT_TIMESTAMP,
  `UpdatedAt` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `Total_Donations` decimal(12,2) DEFAULT '0.00',
  PRIMARY KEY (`DonorID`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donor`
--

LOCK TABLES `donor` WRITE;
/*!40000 ALTER TABLE `donor` DISABLE KEYS */;
INSERT INTO `donor` VALUES (1,'Rajesh Gupta','080-300001','rajesh.gupta@example.com','Bangalore, Karnataka','2025-10-05 01:44:08','2025-11-06 09:32:36',6023.00),(3,'Vikram Singh','044-300003','vikram.singh@example.com','Chennai, Tamil Nadu','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(4,'Priya Rao','040-300004','priya.rao@example.com','Hyderabad, Telangana','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(5,'Arjun Mehta','020-300005','arjun.mehta@example.com','Pune, Maharashtra','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(6,'Sneha Nair','022-300006','sneha.nair@example.com','Mumbai, Maharashtra','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(7,'Kiran Das','011-300007','kiran.das@example.com','Delhi NCR','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(8,'Meera Joshi','033-300008','meera.joshi@example.com','Kolkata, West Bengal','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(9,'Rahul Yadav','0522-300009','rahul.yadav@example.com','Lucknow, Uttar Pradesh','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(10,'Pooja Verma','0612-300010','pooja.verma@example.com','Patna, Bihar','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(11,'Mohit Sharma','0361-300011','mohit.sharma@example.com','Guwahati, Assam','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(12,'Lakshmi Iyer','0141-300012','lakshmi.iyer@example.com','Jaipur, Rajasthan','2025-10-05 01:44:08','2025-10-24 12:06:17',123.00),(13,'Deepak Menon','0172-300013','deepak.menon@example.com','Chandigarh','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(14,'Anand Pillai','0731-300014','anand.pillai@example.com','Indore, Madhya Pradesh','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(15,'Shweta Gupta','0755-300015','shweta.gupta@example.com','Bhopal, Madhya Pradesh','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(16,'Rahul Deshmukh','0712-300016','rahul.deshmukh@example.com','Nagpur, Maharashtra','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(17,'Neha Sharma','0261-300017','neha.sharma@example.com','Surat, Gujarat','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(18,'Ravi Kumar','079-300018','ravi.kumar@example.com','Ahmedabad, Gujarat','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(19,'Priya Mehta','0471-300019','priya.mehta@example.com','Trivandrum, Kerala','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(20,'Vikram Das','0422-300020','vikram.das@example.com','Coimbatore, Tamil Nadu','2025-10-05 01:44:08','2025-10-05 01:44:08',0.00),(21,'Harsha','7899868581','harsha@gmail.com','hello','2025-11-04 23:21:02','2025-11-04 23:21:48',2345.00),(22,'Havy','1234897','havy@gmail.com','bangalore','2025-11-06 09:30:55','2025-11-06 12:47:54',342.00);
/*!40000 ALTER TABLE `donor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `medical_history`
--

DROP TABLE IF EXISTS `medical_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `medical_history` (
  `VictimID` int unsigned NOT NULL,
  `ConditionNumber` int unsigned NOT NULL,
  `ConditionName` varchar(255) NOT NULL,
  `DateOfDiagnosis` date DEFAULT NULL,
  `Notes` text,
  `RecordedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`VictimID`,`ConditionNumber`),
  CONSTRAINT `fk_medhist_victim` FOREIGN KEY (`VictimID`) REFERENCES `victim` (`VictimID`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `medical_history`
--

LOCK TABLES `medical_history` WRITE;
/*!40000 ALTER TABLE `medical_history` DISABLE KEYS */;
INSERT INTO `medical_history` VALUES (1,1,'Asthma','2018-05-12','Uses inhaler','2025-10-05 01:45:07'),(2,1,'Diabetes','2020-03-20','Regular insulin','2025-10-05 01:45:07'),(3,1,'Hypertension','2019-11-15','Medication prescribed','2025-10-05 01:45:07'),(4,1,'Allergy','2021-07-07','Peanut allergy','2025-10-05 01:45:07'),(5,1,'Asthma','2017-09-10','Mild condition','2025-10-05 01:45:07'),(6,1,'Diabetes','2016-02-25','Type 2 diabetes','2025-10-05 01:45:07'),(7,1,'Hypertension','2019-06-18','Controlled with meds','2025-10-05 01:45:07'),(8,1,'Allergy','2020-12-01','Dust allergy','2025-10-05 01:45:07'),(9,1,'Asthma','2018-03-03','Severe condition','2025-10-05 01:45:07'),(10,1,'Diabetes','2021-01-15','Newly diagnosed','2025-10-05 01:45:07'),(11,1,'Hypertension','2015-08-30','On medication','2025-10-05 01:45:07'),(12,1,'Allergy','2019-10-05','Pollen allergy','2025-10-05 01:45:07'),(13,1,'Asthma','2020-04-20','Uses inhaler','2025-10-05 01:45:07'),(14,1,'Diabetes','2018-07-14','Type 1 diabetes','2025-10-05 01:45:07'),(15,1,'Hypertension','2021-05-22','Mild','2025-10-05 01:45:07'),(16,1,'Allergy','2017-09-30','Latex allergy','2025-10-05 01:45:07'),(17,1,'Asthma','2016-12-10','Controlled','2025-10-05 01:45:07'),(18,1,'Diabetes','2019-11-25','Type 2','2025-10-05 01:45:07'),(19,1,'Hypertension','2020-08-08','On medication','2025-10-05 01:45:07'),(20,1,'Allergy','2018-06-12','Food allergy','2025-10-05 01:45:07');
/*!40000 ALTER TABLE `medical_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `relief_camp`
--

DROP TABLE IF EXISTS `relief_camp`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `relief_camp` (
  `CampID` int unsigned NOT NULL AUTO_INCREMENT,
  `CampName` varchar(150) NOT NULL,
  `Location` varchar(255) NOT NULL,
  `Capacity` int unsigned NOT NULL,
  `Contact` varchar(50) DEFAULT NULL,
  `CreatedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  `UpdatedAt` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`CampID`),
  CONSTRAINT `relief_camp_chk_1` CHECK ((`Capacity` > 0))
) ENGINE=InnoDB AUTO_INCREMENT=22 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `relief_camp`
--

LOCK TABLES `relief_camp` WRITE;
/*!40000 ALTER TABLE `relief_camp` DISABLE KEYS */;
INSERT INTO `relief_camp` VALUES (1,'Camp Alpha','Bangalore, Karnataka',500,'080-111111','2025-10-05 01:41:38','2025-10-05 01:41:38'),(2,'Camp Bravo','Mysore, Karnataka',300,'0821-222222','2025-10-05 01:41:38','2025-10-05 01:41:38'),(3,'Camp Charlie','Chennai, Tamil Nadu',400,'044-333333','2025-10-05 01:41:38','2025-10-05 01:41:38'),(4,'Camp Delta','Hyderabad, Telangana',600,'040-444444','2025-10-05 01:41:38','2025-10-05 01:41:38'),(5,'Camp Echo','Pune, Maharashtra',350,'020-555555','2025-10-05 01:41:38','2025-10-05 01:41:38'),(6,'Camp Foxtrot','Mumbai, Maharashtra',700,'022-666666','2025-10-05 01:41:38','2025-10-05 01:41:38'),(7,'Camp Golf','Delhi NCR',800,'011-777777','2025-10-05 01:41:38','2025-10-05 01:41:38'),(8,'Camp Hotel','Kolkata, West Bengal',500,'033-888888','2025-10-05 01:41:38','2025-10-05 01:41:38'),(9,'Camp India','Lucknow, Uttar Pradesh',450,'0522-999999','2025-10-05 01:41:38','2025-10-05 01:41:38'),(10,'Camp Juliet','Patna, Bihar',300,'0612-121212','2025-10-05 01:41:38','2025-10-05 01:41:38'),(11,'Camp Kilo','Guwahati, Assam',250,'0361-232323','2025-10-05 01:41:38','2025-10-05 01:41:38'),(12,'Camp Lima','Jaipur, Rajasthan',400,'0141-343434','2025-10-05 01:41:38','2025-10-05 01:41:38'),(13,'Camp Mike','Chandigarh',350,'0172-454545','2025-10-05 01:41:38','2025-10-05 01:41:38'),(14,'Camp November','Indore, Madhya Pradesh',280,'0731-565656','2025-10-05 01:41:38','2025-10-05 01:41:38'),(15,'Camp Oscar','Bhopal, Madhya Pradesh',420,'0755-676767','2025-10-05 01:41:38','2025-10-05 01:41:38'),(16,'Camp Papa','Nagpur, Maharashtra',380,'0712-787878','2025-10-05 01:41:38','2025-10-05 01:41:38'),(17,'Camp Quebec','Surat, Gujarat',320,'0261-898989','2025-10-05 01:41:38','2025-10-05 01:41:38'),(18,'Camp Romeo','Ahmedabad, Gujarat',360,'079-909090','2025-10-05 01:41:38','2025-10-05 01:41:38'),(19,'Camp Sierra','Trivandrum, Kerala',270,'0471-101010','2025-10-05 01:41:38','2025-10-05 01:41:38'),(20,'Camp Tango','Coimbatore, Tamil Nadu',330,'0422-111213','2025-10-05 01:41:38','2025-10-05 01:41:38'),(21,'apple','idk',13,'123456','2025-11-04 21:06:29','2025-11-04 21:06:29');
/*!40000 ALTER TABLE `relief_camp` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `supply`
--

DROP TABLE IF EXISTS `supply`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `supply` (
  `SupplyID` int unsigned NOT NULL AUTO_INCREMENT,
  `ItemName` varchar(200) NOT NULL,
  `Quantity` int DEFAULT NULL,
  `Unit` varchar(50) DEFAULT 'unit',
  `CampID` int unsigned DEFAULT NULL,
  `LastUpdated` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`SupplyID`),
  KEY `idx_supply_camp` (`CampID`),
  CONSTRAINT `fk_supply_camp` FOREIGN KEY (`CampID`) REFERENCES `relief_camp` (`CampID`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `chk_supply_qty` CHECK ((`Quantity` >= 0))
) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `supply`
--

LOCK TABLES `supply` WRITE;
/*!40000 ALTER TABLE `supply` DISABLE KEYS */;
INSERT INTO `supply` VALUES (1,'Bottled Water',485,'liters',1,'2025-10-13 04:45:05'),(2,'Rice',400,'kg',2,'2025-10-05 01:43:37'),(3,'Blankets',200,'pcs',3,'2025-10-05 01:43:37'),(4,'Canned Food',400,'pcs',4,'2025-10-05 01:43:37'),(5,'First Aid Kits',50,'pcs',5,'2025-10-05 01:43:37'),(6,'Medicines',100,'pcs',6,'2025-10-05 01:43:37'),(7,'Tents',20,'pcs',7,'2025-10-05 01:43:37'),(8,'Masks',1000,'pcs',8,'2025-10-05 01:43:37'),(9,'Sanitizers',200,'liters',9,'2025-10-05 01:43:37'),(10,'Clothes',150,'pcs',10,'2025-10-05 01:43:37'),(11,'Cooking Gas',50,'kg',11,'2025-10-05 01:43:37'),(12,'Soap Bars',300,'pcs',12,'2025-10-05 01:43:37'),(13,'Batteries',100,'pcs',13,'2025-10-05 01:43:37'),(14,'Water Purifiers',10,'pcs',14,'2025-10-05 01:43:37'),(15,'Stretcher',5,'pcs',15,'2025-10-05 01:43:37'),(16,'Lanterns',25,'pcs',16,'2025-10-05 01:43:37'),(17,'Sleeping Bags',50,'pcs',17,'2025-10-05 01:43:37'),(18,'Gloves',200,'pcs',18,'2025-10-05 01:43:37'),(19,'Medical Masks',500,'pcs',19,'2025-10-05 01:43:37'),(20,'Hand Sanitizers',100,'liters',20,'2025-10-05 01:43:37'),(21,'Water Bottle',1,'pcs',1,'2025-10-12 19:18:39'),(22,'Water Bottle',1,'pcs',1,'2025-10-12 19:19:34'),(23,'Rice Bags',50,'kg',1,'2025-10-13 04:59:19'),(24,'Blankets',10,'units',1,'2025-10-13 04:57:21'),(25,'Water Bottles',60,'pcs',1,'2025-10-13 12:04:22'),(26,'First Aid Kits',10,'boxes',1,'2025-10-13 15:39:05'),(27,'Blankets',5,'pieces',3,'2025-10-13 15:39:32'),(28,'Chocolate',2,'unit',2,'2025-10-24 13:58:44');
/*!40000 ALTER TABLE `supply` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_supply_min_qty` BEFORE INSERT ON `supply` FOR EACH ROW BEGIN
    IF NEW.Quantity = 0 THEN
        SET NEW.Quantity = 1;
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_check_supply_quantity` BEFORE INSERT ON `supply` FOR EACH ROW BEGIN
  IF NEW.Quantity < 0 THEN
    SET NEW.Quantity = 0;
  END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_check_low_supply` AFTER INSERT ON `supply` FOR EACH ROW BEGIN
  IF NEW.Quantity < 20 THEN
    INSERT INTO admins (Username, PasswordHash, FullName, Email)
    VALUES ('system_alert', 'na', 'Low Supply Alert', CONCAT('Item low: ', NEW.ItemName))
    ON DUPLICATE KEY UPDATE Email = CONCAT('Item low: ', NEW.ItemName);
  END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_supply_no_negative` BEFORE UPDATE ON `supply` FOR EACH ROW BEGIN
    IF NEW.Quantity < 0 THEN
        SET NEW.Quantity = 0;
    END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `victim`
--

DROP TABLE IF EXISTS `victim`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `victim` (
  `VictimID` int unsigned NOT NULL AUTO_INCREMENT,
  `Name` varchar(150) NOT NULL,
  `Age` int unsigned DEFAULT NULL,
  `City` varchar(100) DEFAULT NULL,
  `State` varchar(100) DEFAULT NULL,
  `Contact` varchar(50) DEFAULT NULL,
  `CampID` int unsigned DEFAULT NULL,
  `RegisteredAt` datetime DEFAULT CURRENT_TIMESTAMP,
  `UpdatedAt` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`VictimID`),
  KEY `idx_victim_camp` (`CampID`),
  CONSTRAINT `fk_victim_camp` FOREIGN KEY (`CampID`) REFERENCES `relief_camp` (`CampID`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `victim_chk_1` CHECK (((`Age` >= 0) and (`Age` <= 120)))
) ENGINE=InnoDB AUTO_INCREMENT=26 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `victim`
--

LOCK TABLES `victim` WRITE;
/*!40000 ALTER TABLE `victim` DISABLE KEYS */;
INSERT INTO `victim` VALUES (1,'Ananya Gupta',25,'Bangalore','Karnataka','080-100001',1,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(2,'Rohit Sharma',30,'Mysore','Karnataka','0821-100002',2,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(3,'Priya Singh',22,'Chennai','Tamil Nadu','044-100003',4,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(4,'Vikram Patel',40,'Hyderabad','Telangana','040-100004',4,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(5,'Sneha Rao',28,'Pune','Maharashtra','020-100005',5,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(6,'Arjun Mehta',35,'Mumbai','Maharashtra','022-100006',6,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(7,'Kiran Das',32,'Delhi','Delhi NCR','011-100007',7,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(8,'Meera Nair',26,'Kolkata','West Bengal','033-100008',8,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(9,'Rahul Yadav',38,'Lucknow','Uttar Pradesh','0522-100009',9,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(10,'Anjali Verma',29,'Patna','Bihar','0612-100010',10,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(11,'Suresh Iyer',45,'Guwahati','Assam','0361-100011',11,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(12,'Pooja Jain',24,'Jaipur','Rajasthan','0141-100012',12,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(13,'Mohit Sharma',31,'Chandigarh','Chandigarh','0172-100013',13,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(14,'Sunita Joshi',27,'Indore','Madhya Pradesh','0731-100014',14,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(15,'Rajesh Menon',33,'Bhopal','Madhya Pradesh','0755-100015',15,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(16,'Lakshmi Narayan',36,'Nagpur','Maharashtra','0712-100016',16,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(17,'Deepak Pillai',23,'Surat','Gujarat','0261-100017',17,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(18,'Anand Reddy',39,'Ahmedabad','Gujarat','079-100018',18,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(19,'Shweta Gupta',21,'Trivandrum','Kerala','0471-100019',19,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(20,'Rahul Deshmukh',34,'Coimbatore','Tamil Nadu','0422-100020',20,'2025-10-05 01:42:45','2025-10-05 01:42:45'),(23,'Riya',20,'Bangalore','Karnataka','1234567890',3,'2025-11-06 01:11:30','2025-11-06 01:11:30'),(24,'idk',21,'Bangalore','Karnataka','1234765',3,'2025-11-06 10:16:13','2025-11-06 10:16:13'),(25,'Ankita',23,'Bangalore','Karnataka','987654321',2,'2025-11-06 12:05:48','2025-11-06 12:05:48');
/*!40000 ALTER TABLE `victim` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `victim_assignment`
--

DROP TABLE IF EXISTS `victim_assignment`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `victim_assignment` (
  `AssignmentID` int unsigned NOT NULL AUTO_INCREMENT,
  `VictimID` int unsigned NOT NULL,
  `VolunteerID` int unsigned DEFAULT NULL,
  `CampID` int unsigned NOT NULL,
  `Role` varchar(100) DEFAULT 'care',
  `AssignedAt` datetime DEFAULT CURRENT_TIMESTAMP,
  `Status` enum('active','completed','cancelled') DEFAULT 'active',
  PRIMARY KEY (`AssignmentID`),
  UNIQUE KEY `uq_assignment_unique` (`VictimID`,`VolunteerID`,`CampID`,`Role`),
  KEY `fk_assignment_camp` (`CampID`),
  KEY `idx_assignment_victim` (`VictimID`),
  KEY `idx_assignment_volunteer` (`VolunteerID`),
  CONSTRAINT `fk_assignment_camp` FOREIGN KEY (`CampID`) REFERENCES `relief_camp` (`CampID`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `fk_assignment_victim` FOREIGN KEY (`VictimID`) REFERENCES `victim` (`VictimID`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_assignment_volunteer` FOREIGN KEY (`VolunteerID`) REFERENCES `volunteer` (`VolunteerID`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `victim_assignment`
--

LOCK TABLES `victim_assignment` WRITE;
/*!40000 ALTER TABLE `victim_assignment` DISABLE KEYS */;
INSERT INTO `victim_assignment` VALUES (1,1,1,1,'care','2025-10-05 01:44:54','active'),(2,2,2,2,'care','2025-10-05 01:44:54','active'),(3,3,3,3,'care','2025-10-05 01:44:54','completed'),(4,4,4,4,'care','2025-10-05 01:44:54','active'),(5,5,5,5,'care','2025-10-05 01:44:54','active'),(6,6,6,6,'care','2025-10-05 01:44:54','completed'),(7,7,7,7,'care','2025-10-05 01:44:54','active'),(8,8,8,8,'care','2025-10-05 01:44:54','cancelled'),(9,9,9,9,'care','2025-10-05 01:44:54','active'),(10,10,10,10,'care','2025-10-05 01:44:54','active'),(11,11,11,11,'care','2025-10-05 01:44:54','active'),(12,12,12,12,'care','2025-10-05 01:44:54','completed'),(13,13,13,13,'care','2025-10-05 01:44:54','active'),(14,14,14,14,'care','2025-10-05 01:44:54','active'),(15,15,15,15,'care','2025-10-05 01:44:54','completed'),(16,16,16,16,'care','2025-10-05 01:44:54','active'),(17,17,17,17,'care','2025-10-05 01:44:54','active'),(18,18,18,18,'care','2025-10-05 01:44:54','cancelled'),(19,19,19,19,'care','2025-10-05 01:44:54','active'),(20,20,20,20,'care','2025-10-05 01:44:54','active');
/*!40000 ALTER TABLE `victim_assignment` ENABLE KEYS */;
UNLOCK TABLES;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
/*!50003 CREATE*/ /*!50017 DEFINER=`root`@`localhost`*/ /*!50003 TRIGGER `trg_validate_volunteer_camp` BEFORE INSERT ON `victim_assignment` FOR EACH ROW BEGIN
  DECLARE v_camp INT;
  SELECT CampID INTO v_camp FROM Volunteer WHERE VolunteerID = NEW.VolunteerID;
  IF NEW.CampID <> v_camp THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Volunteer cannot be assigned to a different camp';
  END IF;
END */;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;

--
-- Table structure for table `volunteer`
--

DROP TABLE IF EXISTS `volunteer`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `volunteer` (
  `VolunteerID` int unsigned NOT NULL AUTO_INCREMENT,
  `Name` varchar(150) NOT NULL,
  `Skills` text,
  `Phone` varchar(50) DEFAULT NULL,
  `CampID` int unsigned DEFAULT NULL,
  `SupervisorID` int unsigned DEFAULT NULL,
  `Availability` enum('full-time','part-time','on-call','unavailable') DEFAULT 'on-call',
  `Role` varchar(100) DEFAULT NULL,
  `RegisteredAt` datetime DEFAULT CURRENT_TIMESTAMP,
  `UpdatedAt` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`VolunteerID`),
  KEY `fk_volunteer_supervisor` (`SupervisorID`),
  KEY `idx_volunteer_camp` (`CampID`),
  CONSTRAINT `fk_volunteer_camp` FOREIGN KEY (`CampID`) REFERENCES `relief_camp` (`CampID`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_volunteer_supervisor` FOREIGN KEY (`SupervisorID`) REFERENCES `volunteer` (`VolunteerID`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `volunteer`
--

LOCK TABLES `volunteer` WRITE;
/*!40000 ALTER TABLE `volunteer` DISABLE KEYS */;
INSERT INTO `volunteer` VALUES (1,'Ramesh Kumar','First Aid, Cooking','080-200001',1,NULL,'full-time','Medic','2025-10-05 01:43:22','2025-10-05 01:43:22'),(2,'Sita Sharma','Cooking, Logistics','0821-200002',2,NULL,'part-time','Coordinator','2025-10-05 01:43:22','2025-10-05 01:43:22'),(3,'Vikram Singh','Rescue, Driving','044-200003',3,NULL,'full-time','Rescuer','2025-10-05 01:43:22','2025-10-05 01:43:22'),(4,'Anjali Rao','First Aid','040-200004',4,NULL,'on-call','Medic','2025-10-05 01:43:22','2025-10-05 01:43:22'),(5,'Arjun Mehta','Cooking','020-200005',5,NULL,'full-time','Helper','2025-10-05 01:43:22','2025-10-05 01:43:22'),(6,'Priya Nair','Logistics','022-200006',6,NULL,'part-time','Coordinator','2025-10-05 01:43:22','2025-10-05 01:43:22'),(7,'Suresh Das','Driving','011-200007',7,NULL,'full-time','Driver','2025-10-05 01:43:22','2025-10-05 01:43:22'),(8,'Meera Joshi','First Aid, Counseling','033-200008',8,NULL,'full-time','Medic','2025-10-05 01:43:22','2025-10-05 01:43:22'),(9,'Rahul Yadav','Rescue','0522-200009',9,NULL,'on-call','Rescuer','2025-10-05 01:43:22','2025-10-05 01:43:22'),(10,'Pooja Verma','Cooking','0612-200010',10,NULL,'part-time','Helper','2025-10-05 01:43:22','2025-10-05 01:43:22'),(11,'Mohit Sharma','Logistics','0361-200011',11,1,'full-time','Coordinator','2025-10-05 01:43:22','2025-10-05 01:43:22'),(12,'Lakshmi Iyer','First Aid','0141-200012',12,2,'on-call','Medic','2025-10-05 01:43:22','2025-10-05 01:43:22'),(13,'Deepak Menon','Driving, Rescue','0172-200013',13,3,'full-time','Driver','2025-10-05 01:43:22','2025-10-05 01:43:22'),(14,'Anand Pillai','Logistics, Cooking','0731-200014',14,4,'full-time','Coordinator','2025-10-05 01:43:22','2025-10-05 01:43:22'),(15,'Shweta Gupta','First Aid','0755-200015',15,5,'part-time','Medic','2025-10-05 01:43:22','2025-10-05 01:43:22'),(16,'Rahul Deshmukh','Rescue, Driving','0712-200016',16,6,'full-time','Rescuer','2025-10-05 01:43:22','2025-10-05 01:43:22'),(17,'Neha Sharma','Cooking','0261-200017',17,7,'on-call','Helper','2025-10-05 01:43:22','2025-10-05 01:43:22'),(18,'Ravi Kumar','Logistics','079-200018',18,8,'full-time','Coordinator','2025-10-05 01:43:22','2025-10-05 01:43:22'),(19,'Priya Mehta','First Aid, Driving','0471-200019',19,9,'full-time','Medic','2025-10-05 01:43:22','2025-10-05 01:43:22'),(20,'Vikram Das','Cooking','0422-200020',20,10,'part-time','Helper','2025-10-05 01:43:22','2025-10-05 01:43:22'),(21,'Rahul Kumar','First Aid, Food Distribution','9876543210',1,NULL,'on-call','Helper','2025-10-13 12:03:43','2025-10-13 12:03:43'),(22,'arpita','hello','23456543',2,1,'on-call','hi','2025-11-06 12:51:52','2025-11-06 12:51:52');
/*!40000 ALTER TABLE `volunteer` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'disaster_relief'
--

--
-- Dumping routines for database 'disaster_relief'
--
/*!50003 DROP FUNCTION IF EXISTS `CountVolunteersInCamp` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` FUNCTION `CountVolunteersInCamp`(c_id INT) RETURNS int
    DETERMINISTIC
BEGIN
  DECLARE total INT;
  SELECT COUNT(*) INTO total FROM volunteer WHERE CampID = c_id;
  RETURN total;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP FUNCTION IF EXISTS `fn_distinct_supply_items` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` FUNCTION `fn_distinct_supply_items`(p_camp INT) RETURNS int
    DETERMINISTIC
BEGIN
  DECLARE cnt INT DEFAULT 0;
  SELECT COUNT(DISTINCT ItemName) INTO cnt FROM Supply WHERE CampID = p_camp;
  RETURN cnt;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP FUNCTION IF EXISTS `GetDonorTotal` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` FUNCTION `GetDonorTotal`(d_id INT) RETURNS decimal(12,2)
    DETERMINISTIC
BEGIN
  DECLARE total DECIMAL(12,2);
  SELECT IFNULL(SUM(Amount),0) INTO total FROM donation WHERE DonorID = d_id;
  RETURN total;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `AddVolunteer` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `AddVolunteer`(
  IN v_name VARCHAR(150),
  IN v_skills TEXT,
  IN v_phone VARCHAR(50),
  IN v_camp INT,
  IN v_role VARCHAR(100)
)
BEGIN
  INSERT INTO volunteer (Name, Skills, Phone, CampID, Role, Availability)
  VALUES (v_name, v_skills, v_phone, v_camp, v_role, 'on-call');
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `RestockSupply` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `RestockSupply`(
  IN s_item VARCHAR(200),
  IN s_qty INT
)
BEGIN
  UPDATE supply
  SET Quantity = Quantity + s_qty, LastUpdated = NOW()
  WHERE ItemName = s_item;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_update_supply` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_update_supply`(IN campId INT, IN item VARCHAR(100), IN qty INT)
BEGIN
  UPDATE supply
  SET Quantity = Quantity + qty
  WHERE CampID = campId AND ItemName = item;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `sp_volunteers_in_camp` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = cp850 */ ;
/*!50003 SET character_set_results = cp850 */ ;
/*!50003 SET collation_connection  = cp850_general_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `sp_volunteers_in_camp`(IN campId INT)
BEGIN
  SELECT VolunteerID, Name, Role, Availability
  FROM volunteer
  WHERE CampID = campId;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2025-11-06 13:51:46
