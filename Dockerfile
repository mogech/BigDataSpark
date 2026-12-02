FROM apache/spark:3.5.8-scala2.12-java17-python3-ubuntu

ADD --chmod=644 https://repo.maven.apache.org/maven2/org/postgresql/postgresql/42.7.8/postgresql-42.7.8.jar /opt/spark/jars/postgresql.jar
