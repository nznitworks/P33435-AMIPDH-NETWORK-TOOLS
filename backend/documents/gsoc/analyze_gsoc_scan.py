#!/usr/bin/env python3
"""
GSOC Scan Analysis Tool
Analyzes GSOC vulnerability and compliance scan results to generate actionable reports.
"""

import csv
import glob
import os
import re
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Tuple, Set


class GSocAnalyzer:
    """Analyzes GSOC scan results and generates markdown reports."""
    
    def __init__(self, scan_dir: str):
        self.scan_dir = scan_dir
        self.vulnerabilities = []
        self.compliances = []
        self.processed_files = []
        self.assumptions = []
        self.deduplication_log = []
        
    def discover_scan_files(self) -> Tuple[List[str], List[str]]:
        """Discover vulnerability and compliance CSV files."""
        vuln_pattern = os.path.join(self.scan_dir, "*_VULNERABILITIES.csv")
        comp_pattern = os.path.join(self.scan_dir, "*_COMPLIANCES.csv")
        
        vuln_files = glob.glob(vuln_pattern)
        comp_files = glob.glob(comp_pattern)
        
        return vuln_files, comp_files
    
    def normalize_severity(self, severity: str) -> str:
        """Normalize severity value to uppercase."""
        if not severity:
            return "UNKNOWN"
        return severity.strip().upper()
    
    def should_include_severity(self, severity: str) -> bool:
        """Check if severity should be included (HIGH or MEDIUM only)."""
        normalized = self.normalize_severity(severity)
        return normalized in ["HIGH", "MEDIUM", "CRITICAL"]
    
    def parse_vulnerabilities(self, file_path: str) -> List[Dict]:
        """Parse vulnerability CSV file."""
        vulnerabilities = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    severity = self.normalize_severity(row.get('SEVERITY', ''))
                    
                    if self.should_include_severity(severity):
                        vuln = {
                            'cve': row.get('CVE', '').strip(),
                            'severity': severity,
                            'cvss': row.get('CVSS', '').strip(),
                            'package': row.get('PACKAGE', '').strip(),
                            'version': row.get('VERSION', '').strip(),
                            'status': row.get('STATUS', '').strip(),
                            'published': row.get('PUBLISHED', '').strip(),
                            'discovered': row.get('DISCOVERED', '').strip(),
                            'link': row.get('LINK', '').strip(),
                            'description': row.get('DESCRIPTION', '').strip()
                        }
                        vulnerabilities.append(vuln)
            
            self.processed_files.append(os.path.basename(file_path))
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            self.assumptions.append(f"Failed to process {os.path.basename(file_path)}: {e}")
        
        return vulnerabilities
    
    def parse_compliances(self, file_path: str) -> List[Dict]:
        """Parse compliance CSV file."""
        compliances = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    severity = self.normalize_severity(row.get('SEVERITY', ''))
                    
                    if self.should_include_severity(severity):
                        comp = {
                            'id': row.get('ID', '').strip(),
                            'title': row.get('TITLE', '').strip(),
                            'severity': severity,
                            'layer_time': row.get('LAYER TIME', '').strip(),
                            'description': row.get('DESCRIPTION', '').strip()
                        }
                        compliances.append(comp)
            
            self.processed_files.append(os.path.basename(file_path))
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            self.assumptions.append(f"Failed to process {os.path.basename(file_path)}: {e}")
        
        return compliances
    
    def deduplicate_vulnerabilities(self, vulnerabilities: List[Dict]) -> List[Dict]:
        """De-duplicate vulnerabilities by CVE + package, keeping highest CVSS."""
        vuln_map = {}
        
        for vuln in vulnerabilities:
            key = (vuln['cve'], vuln['package'])
            
            if key not in vuln_map:
                vuln_map[key] = vuln
            else:
                existing_cvss = self._parse_cvss(vuln_map[key]['cvss'])
                new_cvss = self._parse_cvss(vuln['cvss'])
                
                if new_cvss > existing_cvss:
                    self.deduplication_log.append(
                        f"Duplicate CVE {vuln['cve']} for package {vuln['package']}: "
                        f"kept CVSS {new_cvss} over {existing_cvss}"
                    )
                    vuln_map[key] = vuln
                else:
                    self.deduplication_log.append(
                        f"Duplicate CVE {vuln['cve']} for package {vuln['package']}: "
                        f"kept CVSS {existing_cvss} over {new_cvss}"
                    )
        
        return list(vuln_map.values())
    
    def _parse_cvss(self, cvss_str: str) -> float:
        """Parse CVSS score from string."""
        try:
            return float(cvss_str) if cvss_str else 0.0
        except ValueError:
            return 0.0
    
    def extract_fixed_version(self, status: str) -> str:
        """Extract fixed version from status field."""
        if not status:
            return ""
        
        match = re.search(r'fixed in\s+([^\s,]+)', status, re.IGNORECASE)
        if match:
            return match.group(1)
        
        return ""
    
    def generate_mitigation(self, vuln: Dict) -> str:
        """Generate mitigation recommendation for vulnerability."""
        mitigations = []
        
        fixed_version = self.extract_fixed_version(vuln['status'])
        if fixed_version:
            mitigations.append(f"**Upgrade to version {fixed_version}** as indicated in the scan results.")
        
        if vuln['link']:
            mitigations.append(f"Review vendor advisory: [{vuln['link']}]({vuln['link']})")
        
        if not fixed_version:
            mitigations.append(
                "**Compensating controls**: Consider implementing runtime protection, "
                "network policies to limit exposure, or container isolation measures until a fix is available."
            )
        
        return " ".join(mitigations) if mitigations else "No specific mitigation available. Monitor vendor advisories."
    
    def generate_compliance_mitigation(self, comp: Dict) -> str:
        """Generate mitigation recommendation for compliance finding."""
        comp_id = comp['id']
        title = comp['title'].lower()
        
        if 'setuid' in title or 'setgid' in title:
            return (
                "Remove setuid and setgid permissions from binaries in the container image. "
                "Update Dockerfile to include: `RUN find / -perm /6000 -type f -exec chmod a-s {} \\; || true`"
            )
        
        if 'cis' in title.lower():
            return f"Review CIS Docker Benchmark guidance for finding {comp_id} and apply recommended configuration changes."
        
        return "Review compliance requirement and apply recommended security configuration."
    
    def analyze_resource_impact(self, vuln: Dict) -> Dict[str, str]:
        """Analyze resource impact for vulnerability."""
        impact = {
            'package': f"Direct impact on package: **{vuln['package']}** version {vuln['version']}",
            'container': "",
            'kubernetes': ""
        }
        
        package = vuln['package'].lower()
        
        if package in ['python', 'openssl', 'glibc', 'libc']:
            impact['container'] = (
                f"**Base image impact**: {vuln['package']} is a base system component. "
                "Requires base image update or rebuild."
            )
            impact['kubernetes'] = (
                "**Deployment impact**: All pods using this container image are affected. "
                "Rolling update required across all deployments/statefulsets."
            )
        elif package in ['starlette', 'fastapi', 'flask', 'django']:
            impact['container'] = (
                f"**Application layer impact**: {vuln['package']} is an application framework dependency. "
                "Update requirements.txt and rebuild image."
            )
            impact['kubernetes'] = (
                "**Deployment impact**: Application pods require redeployment. "
                "Consider canary deployment to test fix."
            )
        else:
            impact['container'] = (
                f"**Dependency impact**: {vuln['package']} is a runtime dependency. "
                "Update package manifest and rebuild container image."
            )
            impact['kubernetes'] = (
                "**Deployment impact**: Affected pods need redeployment with updated image."
            )
        
        return impact
    
    def analyze_compliance_resource_impact(self, comp: Dict) -> Dict[str, str]:
        """Analyze resource impact for compliance finding."""
        impact = {
            'package': "N/A - Compliance finding is configuration-based",
            'container': "",
            'kubernetes': ""
        }
        
        title = comp['title'].lower()
        
        if 'setuid' in title or 'setgid' in title:
            impact['container'] = (
                "**Container image**: Requires Dockerfile modification and image rebuild "
                "to remove setuid/setgid permissions."
            )
            impact['kubernetes'] = (
                "**Deployment impact**: New image version needs to be deployed. "
                "Update image tag in deployment manifests."
            )
        else:
            impact['container'] = "**Container configuration**: Review and update container security context."
            impact['kubernetes'] = "**Deployment configuration**: May require pod security policy or security context updates."
        
        return impact
    
    def sort_by_severity(self, items: List[Dict]) -> List[Dict]:
        """Sort findings by severity (CRITICAL, HIGH, MEDIUM)."""
        severity_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3, 'UNKNOWN': 4}
        return sorted(items, key=lambda x: severity_order.get(x['severity'], 4))
    
    def generate_markdown_report(self, output_path: str):
        """Generate comprehensive markdown report."""
        
        vuln_sorted = self.sort_by_severity(self.vulnerabilities)
        comp_sorted = self.sort_by_severity(self.compliances)
        
        critical_count = sum(1 for v in self.vulnerabilities if v['severity'] == 'CRITICAL')
        high_count = sum(1 for v in self.vulnerabilities if v['severity'] == 'HIGH')
        medium_count = sum(1 for v in self.vulnerabilities if v['severity'] == 'MEDIUM')
        
        comp_high_count = sum(1 for c in self.compliances if c['severity'] == 'HIGH')
        comp_medium_count = sum(1 for c in self.compliances if c['severity'] == 'MEDIUM')
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("# GSOC Scan Analysis Report\n\n")
            f.write(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Executive Summary\n\n")
            f.write(f"### Vulnerability Summary\n")
            f.write(f"- **Critical**: {critical_count}\n")
            f.write(f"- **High**: {high_count}\n")
            f.write(f"- **Medium**: {medium_count}\n")
            f.write(f"- **Total**: {len(self.vulnerabilities)}\n\n")
            
            f.write(f"### Compliance Summary\n")
            f.write(f"- **High**: {comp_high_count}\n")
            f.write(f"- **Medium**: {comp_medium_count}\n")
            f.write(f"- **Total**: {len(self.compliances)}\n\n")
            
            if critical_count > 0 or high_count > 0:
                f.write("### Risk Assessment\n")
                f.write("⚠️ **HIGH RISK**: Critical or high severity vulnerabilities detected. Immediate action required.\n\n")
            elif medium_count > 0:
                f.write("### Risk Assessment\n")
                f.write("⚡ **MEDIUM RISK**: Medium severity vulnerabilities detected. Plan remediation within next sprint.\n\n")
            
            f.write("---\n\n")
            
            f.write("## Vulnerability Findings\n\n")
            
            for vuln in vuln_sorted:
                f.write(f"### {vuln['cve']} - {vuln['package']}\n\n")
                f.write(f"**Severity**: {vuln['severity']} | **CVSS**: {vuln['cvss']}\n\n")
                f.write(f"**Package**: {vuln['package']} {vuln['version']}\n\n")
                
                if vuln['description']:
                    f.write(f"**Description**: {vuln['description']}\n\n")
                
                if vuln['status']:
                    f.write(f"**Status**: {vuln['status']}\n\n")
                
                if vuln['published']:
                    f.write(f"**Published**: {vuln['published']}\n\n")
                
                if vuln['discovered']:
                    f.write(f"**Discovered**: {vuln['discovered']}\n\n")
                
                if vuln['link']:
                    f.write(f"**Reference**: {vuln['link']}\n\n")
                
                f.write("#### Recommended Mitigation\n\n")
                f.write(f"{self.generate_mitigation(vuln)}\n\n")
                
                f.write("#### Resource Impact\n\n")
                impact = self.analyze_resource_impact(vuln)
                f.write(f"- **Package Impact**: {impact['package']}\n")
                if impact['container']:
                    f.write(f"- **Container Impact**: {impact['container']}\n")
                if impact['kubernetes']:
                    f.write(f"- **Kubernetes Impact**: {impact['kubernetes']}\n")
                f.write("\n")
                
                f.write("---\n\n")
            
            f.write("## Compliance Findings\n\n")
            
            for comp in comp_sorted:
                f.write(f"### {comp['id']} - {comp['title']}\n\n")
                f.write(f"**Severity**: {comp['severity']}\n\n")
                
                if comp['description']:
                    f.write(f"**Description**: {comp['description']}\n\n")
                
                if comp['layer_time'] and comp['layer_time'] != '1970-01-01T00:00:00Z':
                    f.write(f"**Layer Time**: {comp['layer_time']}\n\n")
                
                f.write("#### Recommended Mitigation\n\n")
                f.write(f"{self.generate_compliance_mitigation(comp)}\n\n")
                
                f.write("#### Resource Impact\n\n")
                impact = self.analyze_compliance_resource_impact(comp)
                f.write(f"- **Package Impact**: {impact['package']}\n")
                if impact['container']:
                    f.write(f"- **Container Impact**: {impact['container']}\n")
                if impact['kubernetes']:
                    f.write(f"- **Kubernetes Impact**: {impact['kubernetes']}\n")
                f.write("\n")
                
                f.write("---\n\n")
            
            f.write("## Prioritized Remediation Plan\n\n")
            
            f.write("### Quick Wins (Immediate - 1-3 days)\n\n")
            quick_wins = [v for v in vuln_sorted if self.extract_fixed_version(v['status'])]
            if quick_wins:
                for vuln in quick_wins[:3]:
                    fixed_ver = self.extract_fixed_version(vuln['status'])
                    f.write(f"- **{vuln['cve']}**: Upgrade {vuln['package']} from {vuln['version']} to {fixed_ver}\n")
            else:
                f.write("- No quick wins identified (no fixed versions available)\n")
            f.write("\n")
            
            f.write("### Critical Path (High Priority - 1 week)\n\n")
            critical_path = [v for v in vuln_sorted if v['severity'] in ['CRITICAL', 'HIGH']]
            if critical_path:
                for vuln in critical_path[:5]:
                    f.write(f"- **{vuln['cve']}** ({vuln['severity']}): {vuln['package']} - {vuln.get('description', 'No description')[:100]}...\n")
            else:
                f.write("- No critical path items identified\n")
            f.write("\n")
            
            f.write("### Long-term Mitigation (2-4 weeks)\n\n")
            no_fix = [v for v in vuln_sorted if not self.extract_fixed_version(v['status'])]
            if no_fix:
                f.write("Vulnerabilities without immediate fixes - require compensating controls:\n\n")
                for vuln in no_fix[:3]:
                    f.write(f"- **{vuln['cve']}**: {vuln['package']} - Monitor vendor advisories and apply workarounds\n")
            else:
                f.write("- All vulnerabilities have available fixes\n")
            f.write("\n")
            
            if self.compliances:
                f.write("### Compliance Remediation\n\n")
                for comp in comp_sorted[:3]:
                    f.write(f"- **{comp['id']}**: {comp['title']}\n")
                f.write("\n")
            
            f.write("---\n\n")
            
            f.write("## Metadata\n\n")
            
            f.write("### Source Files Processed\n\n")
            for file in self.processed_files:
                f.write(f"- {file}\n")
            f.write("\n")
            
            if self.deduplication_log:
                f.write("### De-duplication Log\n\n")
                for log_entry in self.deduplication_log:
                    f.write(f"- {log_entry}\n")
                f.write("\n")
            
            if self.assumptions:
                f.write("### Assumptions and Notes\n\n")
                for assumption in self.assumptions:
                    f.write(f"- {assumption}\n")
                f.write("\n")
            else:
                f.write("### Assumptions and Notes\n\n")
                f.write("- All CSV files processed successfully\n")
                f.write("- Severity filtering: CRITICAL, HIGH, and MEDIUM only\n")
                f.write("- De-duplication applied using CVE + package composite key\n")
                f.write("- Resource impact analysis based on package type and scope\n")
                f.write("\n")
    
    def analyze(self):
        """Run complete analysis workflow."""
        print("🔍 Discovering scan files...")
        vuln_files, comp_files = self.discover_scan_files()
        
        print(f"Found {len(vuln_files)} vulnerability files and {len(comp_files)} compliance files")
        
        print("\n📊 Parsing vulnerability files...")
        all_vulnerabilities = []
        for file in vuln_files:
            vulns = self.parse_vulnerabilities(file)
            all_vulnerabilities.extend(vulns)
            print(f"  - {os.path.basename(file)}: {len(vulns)} findings (HIGH/MEDIUM/CRITICAL)")
        
        print("\n🔄 De-duplicating vulnerabilities...")
        self.vulnerabilities = self.deduplicate_vulnerabilities(all_vulnerabilities)
        print(f"  - Before: {len(all_vulnerabilities)}, After: {len(self.vulnerabilities)}")
        
        print("\n📋 Parsing compliance files...")
        for file in comp_files:
            comps = self.parse_compliances(file)
            self.compliances.extend(comps)
            print(f"  - {os.path.basename(file)}: {len(comps)} findings (HIGH/MEDIUM)")
        
        print("\n📝 Generating markdown report...")
        output_path = os.path.join(self.scan_dir, "gsoc_scan_analysis.md")
        self.generate_markdown_report(output_path)
        print(f"✅ Report generated: {output_path}")
        
        return output_path


def main():
    """Main entry point."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    print("=" * 60)
    print("GSOC Scan Analyzer")
    print("=" * 60)
    print(f"Scan directory: {script_dir}\n")
    
    analyzer = GSocAnalyzer(script_dir)
    report_path = analyzer.analyze()
    
    print("\n" + "=" * 60)
    print(f"Analysis complete! Report available at:")
    print(f"  {report_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
