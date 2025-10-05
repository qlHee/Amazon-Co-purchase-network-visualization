import json
from collections import defaultdict, Counter
from tqdm import tqdm


def parse_amazon_meta(file_path, max_nodes=50):
    """
    解析amazon-meta.txt文件，找到符合group分布要求的前x个节点
    """
    print("Reading amazon-meta.txt...")

    nodes_data = []
    current_node = {}

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()

            if line.startswith('Id:'):
                # 保存上一个节点
                if current_node and 'id' in current_node and 'group' in current_node:
                    nodes_data.append(current_node)

                # 开始新节点
                current_node = {'id': line.split(':')[1].strip()}

            elif line.startswith('title:') and 'id' in current_node:
                current_node['title'] = line.split(':', 1)[1].strip()

            elif line.startswith('group:') and 'id' in current_node:
                current_node['group'] = line.split(':')[1].strip()

        # 保存最后一个节点
        if current_node and 'id' in current_node and 'group' in current_node:
            nodes_data.append(current_node)

    print(f"Total nodes parsed: {len(nodes_data)}")

    # 查找符合group分布要求的前x个节点
    print(f"Finding first {max_nodes} nodes with group distribution requirements...")

    selected_nodes = []

    for i in tqdm(range(len(nodes_data)), desc="Checking nodes"):
        candidate = nodes_data[:i + 1]

        # 统计group分布
        group_counts = Counter([node['group'] for node in candidate])
        total = len(candidate)

        # 检查是否满足条件
        sorted_groups = group_counts.most_common()

        if len(sorted_groups) == 0:
            continue

        valid = True

        # 第一多的不超过40%
        if sorted_groups[0][1] / total > 0.4:
            valid = False

        # 第二多的不超过30%
        if len(sorted_groups) > 1 and sorted_groups[1][1] / total > 0.3:
            valid = False

        # 其余的不超过20%
        for j in range(2, len(sorted_groups)):
            if sorted_groups[j][1] / total > 0.2:
                valid = False
                break

        if valid and len(candidate) >= max_nodes:
            selected_nodes = candidate[:max_nodes]
            break

    if len(selected_nodes) < max_nodes:
        print(f"Warning: Only found {len(selected_nodes)} nodes meeting requirements")
        selected_nodes = nodes_data[:max_nodes]

    # 打印group分布统计
    group_counts = Counter([node['group'] for node in selected_nodes])
    print(f"\nGroup distribution for selected {len(selected_nodes)} nodes:")
    for group, count in group_counts.most_common():
        percentage = (count / len(selected_nodes)) * 100
        print(f"  {group}: {count} ({percentage:.1f}%)")

    return selected_nodes


def parse_amazon_edges(file_path, valid_node_ids):
    """
    解析amazon0302.txt文件，提取相关边
    """
    print("\nReading amazon0302.txt...")

    edges = []
    valid_ids = set(valid_node_ids)

    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in tqdm(lines, desc="Processing edges"):
        if line.startswith('#'):
            continue

        parts = line.strip().split()
        if len(parts) == 2:
            source, target = parts[0], parts[1]

            # 只保留两个节点都在有效节点集合中的边
            if source in valid_ids and target in valid_ids:
                edges.append({'source': source, 'target': target})

    print(f"Total valid edges: {len(edges)}")
    return edges


def create_amazon_json(meta_file, edges_file, output_file, max_nodes=50):
    """
    主函数：创建amazon.json文件
    """
    # 解析meta文件获取节点
    nodes_data = parse_amazon_meta(meta_file, max_nodes)

    # 创建节点ID到标题的映射
    id_to_title = {}
    group_to_num = {}
    group_counter = 1

    nodes = []
    for node in nodes_data:
        node_id = node['id']
        title = node.get('title', f"Product_{node_id}")
        group = node['group']

        # 为group分配数字
        if group not in group_to_num:
            group_to_num[group] = group_counter
            group_counter += 1

        id_to_title[node_id] = f"{node_id}: {title}"
        nodes.append({
            'id': f"{node_id}: {title}",
            'group': group_to_num[group]
        })

    valid_node_ids = [node['id'] for node in nodes_data]

    # 解析边文件
    edges_data = parse_amazon_edges(edges_file, valid_node_ids)

    # 转换边的格式
    links = []
    for edge in edges_data:
        source_id = edge['source']
        target_id = edge['target']

        links.append({
            'source': id_to_title[source_id],
            'target': id_to_title[target_id],
            'value': 1
        })

    # 创建最终的JSON结构
    result = {
        'nodes': nodes,
        'links': links
    }

    # 写入JSON文件
    print(f"\nWriting to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"Successfully created {output_file}")
    print(f"Nodes: {len(nodes)}, Links: {len(links)}")


if __name__ == "__main__":
    # 可以修改max_nodes参数，默认为50
    create_amazon_json(
        meta_file='amazon-meta.txt',
        edges_file='amazon0302.txt',
        output_file='amazon.json',
        max_nodes=50
    )