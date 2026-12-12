-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: skillswap
-- ------------------------------------------------------
-- Server version	8.0.46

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
-- Table structure for table `exchange_feedback`
--

DROP TABLE IF EXISTS `exchange_feedback`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `exchange_feedback` (
  `feedback_id` int NOT NULL AUTO_INCREMENT,
  `request_id` int NOT NULL,
  `reviewer_id` int NOT NULL,
  `reviewee_id` int NOT NULL,
  `rating` int NOT NULL,
  `feedback` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`feedback_id`),
  UNIQUE KEY `unique_student_feedback` (`request_id`,`reviewer_id`),
  KEY `fk_feedback_reviewer` (`reviewer_id`),
  KEY `fk_feedback_reviewee` (`reviewee_id`),
  CONSTRAINT `fk_feedback_request` FOREIGN KEY (`request_id`) REFERENCES `exchange_requests` (`request_id`),
  CONSTRAINT `fk_feedback_reviewee` FOREIGN KEY (`reviewee_id`) REFERENCES `students` (`student_id`),
  CONSTRAINT `fk_feedback_reviewer` FOREIGN KEY (`reviewer_id`) REFERENCES `students` (`student_id`),
  CONSTRAINT `chk_rating` CHECK ((`rating` between 1 and 5))
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `exchange_feedback`
--

LOCK TABLES `exchange_feedback` WRITE;
/*!40000 ALTER TABLE `exchange_feedback` DISABLE KEYS */;
INSERT INTO `exchange_feedback` VALUES (1,8,10,8,5,'good experience','2026-12-10 16:58:50'),(2,9,10,8,5,'very nice','2026-12-10 18:25:24'),(3,3,8,7,4,'nice to meet you and learning with you','2026-12-11 15:55:51');
/*!40000 ALTER TABLE `exchange_feedback` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `exchange_requests`
--

DROP TABLE IF EXISTS `exchange_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `exchange_requests` (
  `request_id` int NOT NULL AUTO_INCREMENT,
  `sender_id` int NOT NULL,
  `receiver_id` int NOT NULL,
  `skill_id` int NOT NULL,
  `message` text,
  `status` varchar(20) DEFAULT 'Pending',
  `request_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `learning_method` varchar(50) DEFAULT NULL,
  `session_date` date DEFAULT NULL,
  `session_time` time DEFAULT NULL,
  `meeting_details` text,
  `exchange_status` varchar(30) DEFAULT 'Scheduled',
  PRIMARY KEY (`request_id`),
  KEY `sender_id` (`sender_id`),
  KEY `receiver_id` (`receiver_id`),
  KEY `skill_id` (`skill_id`),
  CONSTRAINT `exchange_requests_ibfk_1` FOREIGN KEY (`sender_id`) REFERENCES `students` (`student_id`),
  CONSTRAINT `exchange_requests_ibfk_2` FOREIGN KEY (`receiver_id`) REFERENCES `students` (`student_id`),
  CONSTRAINT `exchange_requests_ibfk_3` FOREIGN KEY (`skill_id`) REFERENCES `skills` (`skill_id`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `exchange_requests`
--

LOCK TABLES `exchange_requests` WRITE;
/*!40000 ALTER TABLE `exchange_requests` DISABLE KEYS */;
INSERT INTO `exchange_requests` VALUES (1,3,1,2,'I want to learn Python. Can we exchange skills?','Accepted','2026-11-27 16:14:35',NULL,NULL,NULL,NULL,'Scheduled'),(2,7,1,2,'hello , i want to learn python','Pending','2026-12-09 13:05:40',NULL,NULL,NULL,NULL,'Scheduled'),(3,7,8,4,'hey i want to learn java','Accepted','2026-12-09 13:31:48','Online','2026-12-14','10:00:00','jungle cafe , nashik','Completed'),(4,8,1,2,'will you exchange the skill ?','Pending','2026-12-09 16:18:36',NULL,NULL,NULL,NULL,'Scheduled'),(5,8,1,2,'teach me pythono','Pending','2026-12-09 16:29:48',NULL,NULL,NULL,NULL,'Scheduled'),(6,7,8,4,'i want to learn java!','Accepted','2026-12-09 16:55:39',NULL,NULL,NULL,NULL,'Scheduled'),(7,8,7,9,'i want to learn mysql for the learning how data are stored in database','Rejected','2026-12-09 17:43:53',NULL,NULL,NULL,NULL,'Scheduled'),(8,10,8,7,'want to learn excel for data analysis','Accepted','2026-12-10 15:49:34','Online','2026-12-15','11:30:00','on zoom meeting','Completed'),(9,8,10,11,'wants to learn DSA','Accepted','2026-12-10 17:27:28',NULL,NULL,NULL,NULL,'Completed'),(10,10,7,9,'wants to learn sql','Rejected','2026-12-10 17:58:32',NULL,NULL,NULL,NULL,'Scheduled'),(11,7,8,7,'wassss','Accepted','2026-12-10 18:03:17',NULL,NULL,NULL,NULL,'Scheduled'),(12,9,7,9,'wants to learn mysql','Pending','2026-12-12 04:45:59',NULL,NULL,NULL,NULL,'Scheduled');
/*!40000 ALTER TABLE `exchange_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `skills`
--

DROP TABLE IF EXISTS `skills`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `skills` (
  `skill_id` int NOT NULL AUTO_INCREMENT,
  `student_id` int DEFAULT NULL,
  `skill_name` varchar(100) DEFAULT NULL,
  `skill_type` varchar(50) DEFAULT NULL,
  `description` text,
  PRIMARY KEY (`skill_id`),
  KEY `student_id` (`student_id`),
  CONSTRAINT `skills_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `students` (`student_id`)
) ENGINE=InnoDB AUTO_INCREMENT=16 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `skills`
--

LOCK TABLES `skills` WRITE;
/*!40000 ALTER TABLE `skills` DISABLE KEYS */;
INSERT INTO `skills` VALUES (2,1,'Python','Can Teach','Python programming fundamentals'),(4,8,'javascript','Want to Learn','wants to learn javascript'),(7,8,'excel','Can Teach','pro in ms excel'),(8,8,'web development','Want to Learn','want to start learning in web development'),(9,7,'MySql','Can Teach','i can teach mysql from basics to advance'),(10,8,'Graphics Design','Want to Learn','want to make career in design world'),(11,10,'Data Structure','Can Teach','having a strong foundation in Data Structure'),(12,8,'Communication','Can Teach','lets improve your communication with rahul'),(13,8,'Communication','Can Teach','lets improve your communication with rahul'),(14,10,'CSS','Can Teach','lets design your website with Saniyaa!!!'),(15,9,'Java','Want to Learn','wants to learn java');
/*!40000 ALTER TABLE `skills` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `students`
--

DROP TABLE IF EXISTS `students`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `students` (
  `student_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`student_id`),
  UNIQUE KEY `unique_student_email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `students`
--

LOCK TABLES `students` WRITE;
/*!40000 ALTER TABLE `students` DISABLE KEYS */;
INSERT INTO `students` VALUES (1,'Apeksha','apeksha@gmail.com',NULL),(3,'divya','diya@gmail.com',NULL),(4,'Test Student','teststudent@gmail.com','scrypt:32768:8:1$P8cMecbvRBf5nSgn$94b68c5411098c40424a2185d853dd85629866ee4e181cb7a3c93e81f82bd5191019fce0d72a615c3f89a3a25e6f87d209b038c47467915a9e8f2535617bee00'),(5,'shital','shital@gmail.com','scrypt:32768:8:1$2WI1ojQhJm1VPtgZ$6d0233bb05cdd77e638d11e1947920c6d2f80568de4cddce56a980467af9db56a0e55c0e8d38bc5375a695123b9838d457c7e77f9185c0933e73932c2ca70cdd'),(6,'vaishnavi','vaishnavi@gmail.com','scrypt:32768:8:1$cZUJlhTG2OKbTzM3$a08dda3f954631338e64bf87097e28c59a5d339ae233984856263dcd795eb62b4f70450bb2c17ea5089382c9536334c5c2e21e18f17f3d0878fe6d9b87a18974'),(7,'vijaya','vijaya@gmail.com','scrypt:32768:8:1$Lph6UXxK16xI2b71$6bf4e9d95a8344024889e2d3e6ac40e43b846def098ac3c98b007b6ce743389c972401184cd101207bddec8748fd9dc6cac2c07081df65ecdf58c6b6efdc93d3'),(8,'rahul','rahul@gmail.com','scrypt:32768:8:1$BV5COsb1D248arjf$b5b88ccf479db21252ea789c1b5dd945733992e65708de82cd481c01be2a03f191a08a445a3d8a40af05be3b562a44e1f070fbfd3f621a92de481c71db0d0e56'),(9,'nikhil verma','nikhil@gmail.com','scrypt:32768:8:1$NtaFgu193ZJ1C0KK$a7819f8de5ebd81ba27a5b9e9b69cede9ac9678f60fd8969e614293b287a8c4269056a2faccd08151c8f0148c0a6aa11d7462603965e7823b0a27fc8f1ee18cf'),(10,'saniya','saniya@gmail.com','scrypt:32768:8:1$h4IHW8tYtcQYJnAk$abbc01b421905cc13b3de047ec03e9d208fbe719a9f1f11fe8b2a77df8f3f092a7846ecb7f934915dff590019d962303cdc3a98722101d3c14aa1797da29cc50'),(11,'vaishnavi','vaishnavi@12gmail.com','scrypt:32768:8:1$oL5fryPbPP6klJHY$d0dd8b6c24f4283b98fafd7694a69746de2a4da1d61ca6acf79b48711bfcddc7d5a2bcdfe5c810f53e4b909c52bd6efa09108a391fd3078ac8810f461093c150'),(12,'Anuja','anuja@gmail.com','scrypt:32768:8:1$MidJgleBVSWge96L$c873becee6cfdc44b69b0239f99b21257697035751c6f147259585c71ca77b8e2cbbac16ab4186aa41bfe6be47c8fe221f14e61dbc541965b2cdb2311b46bae0');
/*!40000 ALTER TABLE `students` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-12 23:35:36
