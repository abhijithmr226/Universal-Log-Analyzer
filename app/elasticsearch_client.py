"""
Elasticsearch Client for Log Analyzer
Handles log indexing and searching with Elasticsearch
"""

from elasticsearch import Elasticsearch
from datetime import datetime
import os
import json

class ElasticsearchClient:
    """Client for Elasticsearch operations"""
    
    def __init__(self):
        """Initialize Elasticsearch connection"""
        es_host = os.getenv('ELASTICSEARCH_HOST', 'localhost')
        es_port = int(os.getenv('ELASTICSEARCH_PORT', '9200'))
        
        self.es = Elasticsearch(
            [{'host': es_host, 'port': es_port, 'scheme': 'http'}],
            verify_certs=False,
            request_timeout=30
        )
        
        # Check connection
        try:
            if self.es.ping():
                print(f"✓ Connected to Elasticsearch at {es_host}:{es_port}")
            else:
                print("✗ Elasticsearch connection failed")
        except Exception as e:
            print(f"✗ Elasticsearch error: {e}")
    
    def index_log(self, log_entry, log_type, file_id):
        """
        Index a log entry to Elasticsearch
        
        Args:
            log_entry (dict): Parsed log entry
            log_type (str): Type of log (syslog, usb, network)
            file_id (int): LogFile ID
        """
        try:
            index_name = f"logs-{log_type}-{datetime.now().strftime('%Y.%m.%d')}"
            
            # Add metadata
            doc = {
                **log_entry,
                'log_type': log_type,
                'file_id': file_id,
                'indexed_at': datetime.utcnow().isoformat(),
                '@timestamp': log_entry.get('timestamp', datetime.utcnow()).isoformat() if isinstance(log_entry.get('timestamp'), datetime) else datetime.utcnow().isoformat()
            }
            
            # Index document
            result = self.es.index(
                index=index_name,
                document=doc
            )
            
            return result['result'] == 'created'
            
        except Exception as e:
            print(f"Error indexing log: {e}")
            return False
    
    def bulk_index_logs(self, logs, log_type, file_id):
        """
        Bulk index multiple log entries
        
        Args:
            logs (list): List of parsed log entries
            log_type (str): Type of logs
            file_id (int): LogFile ID
        """
        from elasticsearch.helpers import bulk
        
        try:
            index_name = f"logs-{log_type}-{datetime.now().strftime('%Y.%m.%d')}"
            
            actions = []
            for log in logs:
                doc = {
                    **log,
                    'log_type': log_type,
                    'file_id': file_id,
                    'indexed_at': datetime.utcnow().isoformat(),
                    '@timestamp': log.get('timestamp', datetime.utcnow()).isoformat() if isinstance(log.get('timestamp'), datetime) else datetime.utcnow().isoformat()
                }
                
                actions.append({
                    '_index': index_name,
                    '_source': doc
                })
            
            success, failed = bulk(self.es, actions, raise_on_error=False)
            print(f"✓ Indexed {success} logs to Elasticsearch")
            
            if failed:
                print(f"✗ Failed to index {len(failed)} logs")
            
            return success
            
        except Exception as e:
            print(f"Error bulk indexing: {e}")
            return 0
    
    def search_logs(self, query, log_type=None, start_date=None, end_date=None, size=100):
        """
        Search logs in Elasticsearch
        
        Args:
            query (str): Search query
            log_type (str): Filter by log type
            start_date (datetime): Start date filter
            end_date (datetime): End date filter
            size (int): Number of results
        
        Returns:
            list: Search results
        """
        try:
            # Build query
            must_conditions = []
            
            if query:
                must_conditions.append({
                    'multi_match': {
                        'query': query,
                        'fields': ['message', 'log_message', 'service', 'source_ip', 'destination_ip']
                    }
                })
            
            if log_type:
                must_conditions.append({
                    'term': {'log_type': log_type}
                })
            
            if start_date or end_date:
                date_range = {}
                if start_date:
                    date_range['gte'] = start_date.isoformat()
                if end_date:
                    date_range['lte'] = end_date.isoformat()
                
                must_conditions.append({
                    'range': {'@timestamp': date_range}
                })
            
            search_body = {
                'query': {
                    'bool': {
                        'must': must_conditions if must_conditions else [{'match_all': {}}]
                    }
                },
                'sort': [{'@timestamp': {'order': 'desc'}}],
                'size': size
            }
            
            # Execute search
            index_pattern = f"logs-{log_type}-*" if log_type else "logs-*"
            result = self.es.search(index=index_pattern, body=search_body)
            
            # Extract hits
            logs = []
            for hit in result['hits']['hits']:
                log = hit['_source']
                log['_id'] = hit['_id']
                log['_score'] = hit['_score']
                logs.append(log)
            
            return logs
            
        except Exception as e:
            print(f"Error searching logs: {e}")
            return []
    
    def get_security_alerts(self, severity=None, limit=50):
        """
        Get security alerts from Elasticsearch
        
        Args:
            severity (str): Filter by severity (CRITICAL, HIGH, MEDIUM, LOW)
            limit (int): Number of alerts to return
        
        Returns:
            list: Security alerts
        """
        try:
            query = {'match_all': {}}
            
            if severity:
                query = {'term': {'alert_severity': severity}}
            
            search_body = {
                'query': query,
                'sort': [{'@timestamp': {'order': 'desc'}}],
                'size': limit
            }
            
            result = self.es.search(index='security-alerts-*', body=search_body)
            
            alerts = []
            for hit in result['hits']['hits']:
                alert = hit['_source']
                alert['_id'] = hit['_id']
                alerts.append(alert)
            
            return alerts
            
        except Exception as e:
            print(f"Error getting alerts: {e}")
            return []
    
    def get_log_statistics(self, log_type=None):
        """
        Get aggregated statistics from Elasticsearch
        
        Args:
            log_type (str): Filter by log type
        
        Returns:
            dict: Statistics
        """
        try:
            index_pattern = f"logs-{log_type}-*" if log_type else "logs-*"
            
            search_body = {
                'size': 0,
                'aggs': {
                    'log_types': {
                        'terms': {'field': 'log_type.keyword', 'size': 10}
                    },
                    'severity_distribution': {
                        'terms': {'field': 'severity.keyword', 'size': 10}
                    },
                    'top_services': {
                        'terms': {'field': 'service.keyword', 'size': 10}
                    },
                    'top_source_ips': {
                        'terms': {'field': 'source_ip.keyword', 'size': 10}
                    },
                    'logs_over_time': {
                        'date_histogram': {
                            'field': '@timestamp',
                            'calendar_interval': 'hour'
                        }
                    }
                }
            }
            
            result = self.es.search(index=index_pattern, body=search_body)
            
            stats = {
                'total_logs': result['hits']['total']['value'],
                'log_types': result['aggregations']['log_types']['buckets'],
                'severity_distribution': result['aggregations']['severity_distribution']['buckets'],
                'top_services': result['aggregations']['top_services']['buckets'],
                'top_source_ips': result['aggregations']['top_source_ips']['buckets'],
                'timeline': result['aggregations']['logs_over_time']['buckets']
            }
            
            return stats
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
